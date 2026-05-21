"""Entry point — wires full audit pipeline with eval and human review."""

from __future__ import annotations

import asyncio
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

# Ensure azure-auditor package root is on sys.path
_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from agents.orchestrator import build_synthesis_request, evaluate_proceed_policy
from agents.reporter_agent import run_reporter
from agents.retry_runners import (
    compute_final_score,
    run_pillar_with_retry,
    run_synthesis_with_retry,
)
from config import SUBSCRIPTION_IDS, TENANT_ID
from eval.golden import GOLDEN_DATASET
from eval.thresholds import PRODUCTION_THRESHOLDS
from models.contracts import AuditTask, Pillar, RunDashboard, Severity
from review.dashboard import print_delivery_status, print_review_item, print_run_dashboard
from review.queue import build_review_queue


async def main() -> None:
    run_id = str(uuid.uuid4())
    tenant_id = TENANT_ID or "stub-tenant"
    subscription_ids = SUBSCRIPTION_IDS or ["00000000-0000-0000-0000-000000000001"]
    thresholds = PRODUCTION_THRESHOLDS

    base_task = AuditTask(
        run_id=run_id,
        tenant_id=tenant_id,
        subscription_ids=subscription_ids,
        pillar=Pillar.NETWORKING,
    )

    pillar_outcomes = await asyncio.gather(
        *[
            run_pillar_with_retry(pillar, base_task, thresholds)
            for pillar in Pillar
        ]
    )
    pillar_results, pillar_judgements, pillar_metadata = zip(*pillar_outcomes)

    should_proceed, degraded = evaluate_proceed_policy(list(pillar_results))
    if not should_proceed:
        raise RuntimeError("Audit aborted — critical pillar failure")

    synthesis_request = build_synthesis_request(
        run_id, list(pillar_results), degraded
    )
    audit_summary, synthesis_judgement, synthesis_retries = await run_synthesis_with_retry(
        synthesis_request,
        GOLDEN_DATASET["compound_findings"],
        thresholds,
    )

    final_score = compute_final_score(list(pillar_judgements), synthesis_judgement)
    delivered = final_score >= thresholds.min_overall_score_to_deliver

    review_items = build_review_queue(
        run_id=run_id,
        pillar_results=list(pillar_results),
        pillar_judgements=list(pillar_judgements),
        pillar_metadata=list(pillar_metadata),
        synthesis_judgement=synthesis_judgement,
        audit_summary=audit_summary,
        final_score=final_score,
        thresholds=thresholds,
    )

    flag_reasons = [i.reason for i in review_items if i.tier == 2]
    dashboard = RunDashboard(
        run_id=run_id,
        tenant_id=tenant_id,
        timestamp=datetime.now(timezone.utc).isoformat(),
        overall_score=final_score,
        delivered=delivered,
        flagged_for_review=bool(flag_reasons),
        flag_reasons=flag_reasons,
        pillar_metadata=list(pillar_metadata),
        synthesis_score=synthesis_judgement.score,
        synthesis_retried=synthesis_retries > 0,
        total_findings=len(audit_summary.findings),
        critical_findings=sum(
            1 for f in audit_summary.findings if f.severity == Severity.CRITICAL
        ),
        low_confidence_findings=[
            f.finding_id for f in audit_summary.findings if f.confidence < 0.70
        ],
        human_review_items=review_items,
    )

    report = await run_reporter(audit_summary)

    print_run_dashboard(dashboard)
    for item in [i for i in review_items if i.tier == 2]:
        print_review_item(item)
    print(report)
    print_delivery_status(run_id, final_score, delivered, thresholds)


if __name__ == "__main__":
    asyncio.run(main())
