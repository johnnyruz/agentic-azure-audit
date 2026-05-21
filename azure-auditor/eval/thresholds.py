"""Configurable quality thresholds for eval gates."""

from dataclasses import dataclass


@dataclass
class EvalThresholds:
    min_pillar_score: float = 0.75
    max_false_positives: int = 0
    max_missed_criticals: int = 0
    min_synthesis_score: float = 0.80
    min_compound_finding_recall: float = 0.90
    max_pillar_retries: int = 2
    max_synthesis_retries: int = 1
    min_overall_score_to_deliver: float = 0.85


PRODUCTION_THRESHOLDS = EvalThresholds()

STRICT_THRESHOLDS = EvalThresholds(
    min_pillar_score=0.90,
    max_false_positives=0,
    max_missed_criticals=0,
    min_synthesis_score=0.92,
    min_compound_finding_recall=0.95,
    max_pillar_retries=1,
    max_synthesis_retries=0,
    min_overall_score_to_deliver=0.92,
)
