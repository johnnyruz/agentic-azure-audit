"""Eval result Pydantic models."""

from enum import Enum

from pydantic import BaseModel


class JudgeVerdict(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    PARTIAL = "partial"


class FindingJudgement(BaseModel):
    verdict: JudgeVerdict
    is_grounded_in_evidence: bool
    is_severity_correct: bool
    is_recommendation_actionable: bool
    reasoning: str
    score: float


class PillarJudgement(BaseModel):
    verdict: JudgeVerdict
    tools_used_appropriately: bool
    missed_findings: list[str]
    false_positives: list[str]
    tool_efficiency_score: float
    reasoning: str
    score: float


class SynthesisJudgement(BaseModel):
    verdict: JudgeVerdict
    compound_findings_correct: bool
    deduplication_correct: bool
    health_score_reasonable: bool
    missed_compound_risks: list[str]
    reasoning: str
    score: float


class AuditJudgement(BaseModel):
    verdict: JudgeVerdict
    finding_recall: float
    finding_precision: float
    severity_accuracy: float
    overall_score: float
    reasoning: str
