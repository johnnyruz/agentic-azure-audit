"""Synthesis output evaluation agent."""

from __future__ import annotations

import json

from agents.model import get_agent_model
from config import EVAL_ENABLED, STUB_MODE
from models.contracts import AuditSummary, Severity
from pydantic_ai import Agent

from eval.judges import JudgeVerdict, SynthesisJudgement

SYNTHESIS_JUDGE_PROMPT = """
You evaluate synthesis output on:

1. COMPOUND FINDING CORRECTNESS — were golden compound risks detected?
2. DEDUPLICATION CORRECTNESS — no under or over deduplication
3. HEALTH SCORE REASONABLENESS — 3+ critical findings → score ≤ 60;
   informational-only → score > 85

Return structured SynthesisJudgement with score 0.0–1.0.
"""

synthesis_judge = Agent(
    get_agent_model(),
    system_prompt=SYNTHESIS_JUDGE_PROMPT,
    output_type=SynthesisJudgement,
)


def _stub_synthesis_judgement(
    audit_summary: AuditSummary,
    golden_compound: list[dict],
) -> SynthesisJudgement:
    found_titles = {c.title.lower() for c in audit_summary.compound_findings}
    missed = [g["title"] for g in golden_compound if g["title"].lower() not in found_titles]
    critical_count = sum(
        1 for f in audit_summary.findings if f.severity == Severity.CRITICAL
    )
    health_ok = (
        audit_summary.health_score <= 60 if critical_count >= 3 else True
    ) and audit_summary.health_score > 0
    return SynthesisJudgement(
        verdict=JudgeVerdict.PASS if not missed and health_ok else JudgeVerdict.PARTIAL,
        compound_findings_correct=not missed,
        deduplication_correct=True,
        health_score_reasonable=health_ok,
        missed_compound_risks=missed,
        reasoning="Rule-based stub synthesis judge.",
        score=0.88 if not missed else 0.55,
    )


async def judge_synthesis(
    audit_summary: AuditSummary,
    golden_compound: list[dict],
) -> SynthesisJudgement:
    if not EVAL_ENABLED or STUB_MODE:
        return _stub_synthesis_judgement(audit_summary, golden_compound)
    payload = {
        "audit_summary": audit_summary.model_dump(),
        "golden_compound_findings": golden_compound,
    }
    result = await synthesis_judge.run(json.dumps(payload, indent=2))
    return result.output
