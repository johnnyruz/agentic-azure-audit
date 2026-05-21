"""Orchestrator — pure state machine for pillar dispatch and proceed policy."""

from __future__ import annotations

import asyncio

from models.contracts import (
    AuditTask,
    Pillar,
    PillarResult,
    PillarStatus,
    SynthesisRequest,
)

from agents.pillar_agents import run_pillar_agent

MIN_PILLARS_TO_PROCEED = 5
CRITICAL_PILLARS = [Pillar.SECURITY, Pillar.IDENTITY]


async def run_pillar(pillar: Pillar, task: AuditTask) -> PillarResult:
    """Dispatch a single pillar agent. Returns FAILED PillarResult on exception."""
    task = task.model_copy(update={"pillar": pillar})
    try:
        return await run_pillar_agent(task)
    except Exception as e:
        return PillarResult(
            run_id=task.run_id,
            pillar=pillar,
            status=PillarStatus.FAILED,
            findings=[],
            tools_called=[],
            confidence_avg=0.0,
            tokens_used=0,
            latency_ms=0,
            error=str(e),
        )


async def run_all_pillars(base_task: AuditTask) -> list[PillarResult]:
    """Dispatch all 6 pillar agents in parallel."""
    tasks = [run_pillar(pillar, base_task) for pillar in Pillar]
    return list(await asyncio.gather(*tasks))


def evaluate_proceed_policy(results: list[PillarResult]) -> tuple[bool, list[Pillar]]:
    """
    Returns (should_proceed, degraded_pillars).
    Aborts if any CRITICAL_PILLAR failed or fewer than MIN_PILLARS completed.
    """
    completed = [r for r in results if r.status == PillarStatus.COMPLETE]
    failed = [r for r in results if r.status == PillarStatus.FAILED]
    degraded = [r.pillar for r in results if r.status != PillarStatus.COMPLETE]

    if any(r.pillar in CRITICAL_PILLARS for r in failed):
        return False, degraded
    if len(completed) < MIN_PILLARS_TO_PROCEED:
        return False, degraded
    return True, degraded


def build_synthesis_request(
    run_id: str,
    results: list[PillarResult],
    degraded_pillars: list[Pillar],
    prior_run=None,
) -> SynthesisRequest:
    return SynthesisRequest(
        run_id=run_id,
        completed_pillars=[r.pillar for r in results if r.status == PillarStatus.COMPLETE],
        degraded_pillars=degraded_pillars,
        pillar_results=results,
        prior_run=prior_run,
    )


async def run_audit(
    run_id: str,
    tenant_id: str,
    subscription_ids: list[str],
) -> SynthesisRequest:
    base_task = AuditTask(
        run_id=run_id,
        tenant_id=tenant_id,
        subscription_ids=subscription_ids,
        pillar=Pillar.NETWORKING,
    )
    results = await run_all_pillars(base_task)
    should_proceed, degraded_pillars = evaluate_proceed_policy(results)
    if not should_proceed:
        raise RuntimeError(f"Audit aborted — critical pillar failure: {degraded_pillars}")
    return build_synthesis_request(run_id, results, degraded_pillars)
