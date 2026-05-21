"""Translate failed judgements into specific retry instructions."""

from __future__ import annotations

from models.contracts import Pillar, PillarResult

from eval.judges import JudgeVerdict, PillarJudgement, SynthesisJudgement
from eval.thresholds import EvalThresholds


def build_pillar_retry_instructions(
    pillar: Pillar,
    original_result: PillarResult,
    judgement: PillarJudgement,
) -> str:
    """Produce specific retry instructions for a pillar agent."""
    parts: list[str] = [
        f"Retry pass for {pillar.value} pillar. Address the following eval failures:",
    ]
    if judgement.missed_findings:
        parts.append(
            "MISSED FINDINGS — investigate and report with evidence:\n"
            + "\n".join(f"  - {m}" for m in judgement.missed_findings)
        )
    if judgement.false_positives:
        parts.append(
            "FALSE POSITIVES — remove or correct these findings:\n"
            + "\n".join(f"  - {fp}" for fp in judgement.false_positives)
        )
    if not judgement.tools_used_appropriately:
        called = [t.tool_name for t in original_result.tools_called]
        parts.append(
            f"TOOL USE — re-examine tool coverage. Tools called: {called or 'none'}. "
            "Ensure each finding is grounded in a supporting tool response."
        )
    if judgement.tool_efficiency_score < 0.8:
        parts.append(
            "EFFICIENCY — eliminate redundant tool calls with identical parameters."
        )
    parts.append(f"Judge reasoning: {judgement.reasoning}")
    return "\n\n".join(parts)


def build_synthesis_retry_instructions(judgement: SynthesisJudgement) -> str:
    """Produce specific retry instructions for synthesis."""
    parts: list[str] = ["Synthesis retry — address eval failures:"]
    if judgement.missed_compound_risks:
        parts.append(
            "MISSED COMPOUND RISKS — re-examine these cross-pillar combinations:\n"
            + "\n".join(f"  - {r}" for r in judgement.missed_compound_risks)
        )
    if not judgement.deduplication_correct:
        parts.append(
            "DEDUPLICATION — merge findings sharing the same resource and root cause; "
            "do not over-merge distinct issues."
        )
    if not judgement.health_score_reasonable:
        parts.append(
            "HEALTH SCORE — recalibrate: 3+ critical findings should not exceed score 60; "
            "informational-only audits should exceed 85."
        )
    if not judgement.compound_findings_correct:
        parts.append("COMPOUND FINDINGS — verify all cross-pillar critical combinations.")
    parts.append(f"Judge reasoning: {judgement.reasoning}")
    return "\n\n".join(parts)


def should_retry_pillar(judgement: PillarJudgement, thresholds: EvalThresholds) -> bool:
    if judgement.verdict == JudgeVerdict.PASS:
        return False
    if judgement.score < thresholds.min_pillar_score:
        return True
    if len(judgement.false_positives) > thresholds.max_false_positives:
        return True
    missed_criticals = sum(
        1 for m in judgement.missed_findings if "critical" in m.lower()
    )
    if missed_criticals > thresholds.max_missed_criticals:
        return True
    return False


def should_retry_synthesis(judgement: SynthesisJudgement, thresholds: EvalThresholds) -> bool:
    if judgement.verdict == JudgeVerdict.PASS:
        return False
    return judgement.score < thresholds.min_synthesis_score
