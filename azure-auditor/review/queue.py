"""Build prioritized human review queue."""

from __future__ import annotations

import uuid

from eval.judges import PillarJudgement, SynthesisJudgement
from eval.thresholds import EvalThresholds
from models.contracts import (
    AuditSummary,
    Finding,
    PillarResult,
    PillarRunMetadata,
    ReviewItem,
    Severity,
)


def build_review_queue(
    run_id: str,
    pillar_results: list[PillarResult],
    pillar_judgements: list[PillarJudgement],
    pillar_metadata: list[PillarRunMetadata],
    synthesis_judgement: SynthesisJudgement,
    audit_summary: AuditSummary,
    final_score: float,
    thresholds: EvalThresholds,
) -> list[ReviewItem]:
    """Inspect pipeline outputs; return ReviewItems ordered by severity."""
    items: list[ReviewItem] = []

    for meta, judgement in zip(pillar_metadata, pillar_judgements, strict=False):
        if meta.missed_critical_count > 0:
            items.append(
                ReviewItem(
                    item_id=str(uuid.uuid4()),
                    run_id=run_id,
                    tier=2,
                    layer="pillar",
                    reason=f"Missed {meta.missed_critical_count} critical finding(s) after retries",
                    data={
                        "pillar": meta.pillar.value,
                        "missed_findings": judgement.missed_findings,
                        "score": meta.final_score,
                    },
                )
            )
        if meta.false_positive_count > thresholds.max_false_positives:
            items.append(
                ReviewItem(
                    item_id=str(uuid.uuid4()),
                    run_id=run_id,
                    tier=2,
                    layer="pillar",
                    reason="High false positive rate on pillar findings",
                    data={
                        "pillar": meta.pillar.value,
                        "false_positives": judgement.false_positives,
                    },
                )
            )

    low_conf: list[Finding] = [
        f for f in audit_summary.findings if f.confidence < 0.70
    ]
    for finding in low_conf:
        items.append(
            ReviewItem(
                item_id=str(uuid.uuid4()),
                run_id=run_id,
                tier=2,
                layer="finding",
                reason=f"Low confidence finding ({finding.confidence:.2f})",
                data=finding.model_dump(),
            )
        )

    if synthesis_judgement.missed_compound_risks:
        items.append(
            ReviewItem(
                item_id=str(uuid.uuid4()),
                run_id=run_id,
                tier=2,
                layer="synthesis",
                reason="Missed compound cross-pillar risks",
                data={"missed": synthesis_judgement.missed_compound_risks},
            )
        )

    if final_score < thresholds.min_overall_score_to_deliver:
        items.append(
            ReviewItem(
                item_id=str(uuid.uuid4()),
                run_id=run_id,
                tier=2,
                layer="report",
                reason=f"Overall score {final_score:.2f} below delivery threshold",
                data={
                    "final_score": final_score,
                    "threshold": thresholds.min_overall_score_to_deliver,
                },
            )
        )

    items.append(
        ReviewItem(
            item_id=str(uuid.uuid4()),
            run_id=run_id,
            tier=3,
            layer="delivery",
            reason="Consultant sign-off required before client delivery",
            data={
                "health_score": audit_summary.health_score,
                "critical_count": sum(
                    1 for f in audit_summary.findings if f.severity == Severity.CRITICAL
                ),
                "final_score": final_score,
            },
        )
    )

    tier_order = {2: 0, 1: 1, 3: 2}
    items.sort(key=lambda i: (tier_order.get(i.tier, 1), i.tier))
    return items
