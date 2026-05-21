"""Retry-aware pillar and synthesis runners with eval feedback."""

from __future__ import annotations

from eval.feedback import (
    build_pillar_retry_instructions,
    build_synthesis_retry_instructions,
    should_retry_pillar,
    should_retry_synthesis,
)
from eval.golden import golden_for_pillar
from eval.judges import PillarJudgement, SynthesisJudgement
from eval.pillar_judge import judge_pillar
from eval.synthesis_judge import judge_synthesis
from eval.thresholds import EvalThresholds
from models.contracts import (
    AuditSummary,
    AuditTask,
    Pillar,
    PillarResult,
    PillarRunMetadata,
    PillarStatus,
    RetryEvent,
    SynthesisRequest,
)

from agents.orchestrator import run_pillar
from agents.synthesis_agent import run_synthesis


def build_pillar_metadata(
    result: PillarResult,
    judgement: PillarJudgement,
    retries: int,
    retry_events: list[RetryEvent],
) -> PillarRunMetadata:
    redundant = 0
    seen: set[str] = set()
    for t in result.tools_called:
        key = f"{t.tool_name}:{t.params}"
        if key in seen:
            redundant += 1
        seen.add(key)
    confidences = [f.confidence for f in result.findings]
    missed_critical = sum(
        1 for m in judgement.missed_findings if "critical" in m.lower()
    )
    return PillarRunMetadata(
        pillar=result.pillar,
        status=result.status,
        final_score=judgement.score,
        retries_triggered=retries,
        retry_events=retry_events,
        tools_called_count=len(result.tools_called),
        redundant_tool_calls=redundant,
        avg_finding_confidence=(
            sum(confidences) / len(confidences) if confidences else 0.0
        ),
        missed_critical_count=missed_critical,
        false_positive_count=len(judgement.false_positives),
        latency_ms=result.latency_ms,
        tokens_used=result.tokens_used,
    )


async def run_pillar_with_retry(
    pillar: Pillar,
    task: AuditTask,
    thresholds: EvalThresholds,
    max_retries: int | None = None,
) -> tuple[PillarResult, PillarJudgement, PillarRunMetadata]:
    if max_retries is None:
        max_retries = thresholds.max_pillar_retries
    golden = golden_for_pillar(pillar.value)
    attempt = 0
    retry_instructions: str | None = None
    retry_events: list[RetryEvent] = []

    while attempt <= max_retries:
        run_task = task.model_copy(
            update={
                "pillar": pillar,
                "retry_instructions": retry_instructions,
            }
        )
        result = await run_pillar(pillar, run_task)
        judgement = await judge_pillar(result, golden)

        if not should_retry_pillar(judgement, thresholds):
            meta = build_pillar_metadata(result, judgement, attempt, retry_events)
            return result, judgement, meta

        if attempt == max_retries:
            result = result.model_copy(update={"status": PillarStatus.PARTIAL})
            meta = build_pillar_metadata(result, judgement, attempt, retry_events)
            return result, judgement, meta

        retry_instructions = build_pillar_retry_instructions(pillar, result, judgement)
        retry_events.append(
            RetryEvent(
                attempt=attempt + 1,
                reason=judgement.reasoning[:200],
                instructions=retry_instructions[:500],
            )
        )
        attempt += 1

    raise RuntimeError("unreachable")


async def run_synthesis_with_retry(
    request: SynthesisRequest,
    golden_compound: list[dict],
    thresholds: EvalThresholds,
) -> tuple[AuditSummary, SynthesisJudgement, int]:
    max_retries = thresholds.max_synthesis_retries
    attempt = 0
    retries_triggered = 0
    retry_instructions: str | None = None

    while attempt <= max_retries:
        req = request.model_copy(update={"retry_instructions": retry_instructions})
        summary = await run_synthesis(req)
        judgement = await judge_synthesis(summary, golden_compound)

        if not should_retry_synthesis(judgement, thresholds):
            return summary, judgement, retries_triggered

        if attempt == max_retries:
            return summary, judgement, retries_triggered

        retry_instructions = build_synthesis_retry_instructions(judgement)
        retries_triggered += 1
        attempt += 1

    raise RuntimeError("unreachable")


def compute_final_score(
    pillar_judgements: list[PillarJudgement],
    synthesis_judgement: SynthesisJudgement,
) -> float:
    if not pillar_judgements:
        return synthesis_judgement.score
    pillar_avg = sum(pj.score for pj in pillar_judgements) / len(pillar_judgements)
    return pillar_avg * 0.6 + synthesis_judgement.score * 0.4
