"""Orchestrates finding, pillar, and synthesis eval layers."""

from __future__ import annotations

import asyncio

from models.contracts import AuditSummary, PillarResult, SynthesisRequest

from eval.finding_judge import judge_finding
from eval.judges import AuditJudgement, JudgeVerdict
from eval.pillar_judge import judge_pillar
from eval.synthesis_judge import judge_synthesis


async def _eval_pillar(pillar_result: PillarResult, golden: list[dict]) -> tuple[list, object]:
    finding_tasks = [judge_finding(f) for f in pillar_result.findings]
    finding_judgements = await asyncio.gather(*finding_tasks) if finding_tasks else []
    pillar_judgement = await judge_pillar(pillar_result, golden)
    return finding_judgements, pillar_judgement


async def run_full_eval(
    pillar_results: list[PillarResult],
    synthesis_request: SynthesisRequest,
    audit_summary: AuditSummary,
    golden: dict,
) -> AuditJudgement:
    """Run pillar evals in parallel, synthesis eval, roll up to AuditJudgement."""
    pillar_golden = golden.get("pillars", {})
    pillar_tasks = [
        _eval_pillar(pr, pillar_golden.get(pr.pillar.value, []))
        for pr in pillar_results
    ]
    pillar_evals = await asyncio.gather(*pillar_tasks)
    pillar_judgements = [pe[1] for pe in pillar_evals]
    all_finding_judgements = [fj for pe in pillar_evals for fj in pe[0]]

    synthesis_judgement = await judge_synthesis(
        audit_summary,
        golden.get("compound_findings", []),
    )

    missed_total = sum(len(pj.missed_findings) for pj in pillar_judgements)
    fp_total = sum(len(pj.false_positives) for pj in pillar_judgements)
    finding_count = sum(len(pr.findings) for pr in pillar_results)
    golden_count = sum(len(v) for v in pillar_golden.values())

    recall = 1.0 - (missed_total / golden_count) if golden_count else 1.0
    precision = 1.0 - (fp_total / finding_count) if finding_count else 1.0
    severity_scores = [fj.score for fj in all_finding_judgements if fj.is_severity_correct]
    severity_accuracy = (
        sum(severity_scores) / len(severity_scores) if severity_scores else 1.0
    )
    pillar_scores = [pj.score for pj in pillar_judgements]
    overall = (
        (sum(pillar_scores) / len(pillar_scores) if pillar_scores else 0.0) * 0.6
        + synthesis_judgement.score * 0.4
    )
    verdict = (
        JudgeVerdict.PASS
        if overall >= 0.85 and recall >= 0.9
        else JudgeVerdict.PARTIAL
        if overall >= 0.6
        else JudgeVerdict.FAIL
    )
    return AuditJudgement(
        verdict=verdict,
        finding_recall=max(0.0, min(1.0, recall)),
        finding_precision=max(0.0, min(1.0, precision)),
        severity_accuracy=severity_accuracy,
        overall_score=overall,
        reasoning=(
            f"Evaluated {len(pillar_results)} pillars, {finding_count} findings, "
            f"synthesis score {synthesis_judgement.score:.2f}."
        ),
    )
