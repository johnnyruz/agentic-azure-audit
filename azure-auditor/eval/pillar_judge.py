"""Pillar agent behavior evaluation."""

from __future__ import annotations

from agents.model import get_agent_model
from config import EVAL_ENABLED, STUB_MODE
from models.contracts import PillarResult
from pydantic_ai import Agent

from eval.golden import golden_for_pillar
from eval.judges import JudgeVerdict, PillarJudgement

PILLAR_JUDGE_PROMPT = """
You evaluate pillar agent audit behavior on:

1. TOOL USE APPROPRIATENESS — findings must be supported by tool calls in tools_called.
   Penalize redundant identical tool calls and missing critical tool usage.

2. MISSED FINDINGS (recall) — compare pillar findings against golden_findings list.
   A missed CRITICAL golden finding is a severe failure.

3. FALSE POSITIVES (precision) — findings not in golden set and not supportable from evidence.

Tool efficiency: start at 1.0; deduct 0.1 per redundant call, 0.2 per missing critical tool.
Return structured PillarJudgement with score 0.0–1.0.
"""

pillar_judge = Agent(
    get_agent_model(),
    system_prompt=PILLAR_JUDGE_PROMPT,
    output_type=PillarJudgement,
)


def _match_golden(pillar_result: PillarResult, golden_findings: list[dict]) -> PillarJudgement:
    titles = {f.title.lower() for f in pillar_result.findings}
    missed = [g["title"] for g in golden_findings if g["title"].lower() not in titles]
    false_pos: list[str] = []
    if golden_findings:
        for f in pillar_result.findings:
            if not any(g["title"].lower() == f.title.lower() for g in golden_findings):
                false_pos.append(f.title)
    score = 1.0 - (0.25 * len(missed)) - (0.1 * len(false_pos))
    score = max(0.0, min(1.0, score))
    verdict = (
        JudgeVerdict.PASS
        if not missed and score >= 0.75
        else JudgeVerdict.PARTIAL
        if score >= 0.5
        else JudgeVerdict.FAIL
    )
    return PillarJudgement(
        verdict=verdict,
        tools_used_appropriately=bool(pillar_result.tools_called) or not pillar_result.findings,
        missed_findings=missed,
        false_positives=false_pos,
        tool_efficiency_score=0.9,
        reasoning="Rule-based stub pillar judge compared titles to golden set.",
        score=score,
    )


async def judge_pillar(
    pillar_result: PillarResult,
    golden_findings: list[dict] | None = None,
) -> PillarJudgement:
    if golden_findings is None:
        golden_findings = golden_for_pillar(pillar_result.pillar.value)
    if not EVAL_ENABLED or STUB_MODE:
        return _match_golden(pillar_result, golden_findings)
    payload = {
        "pillar_result": pillar_result.model_dump(),
        "golden_findings": golden_findings,
    }
    import json

    result = await pillar_judge.run(json.dumps(payload, indent=2))
    return result.output
