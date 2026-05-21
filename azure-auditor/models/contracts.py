"""Pydantic data contracts for inter-agent communication."""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class Pillar(str, Enum):
    IDENTITY = "identity"
    NETWORKING = "networking"
    SECURITY = "security"
    COST = "cost"
    GOVERNANCE = "governance"
    RELIABILITY = "reliability"


class Severity(str, Enum):
    CRITICAL = "critical"
    WARNING = "warning"
    INFORMATIONAL = "informational"


class PillarStatus(str, Enum):
    COMPLETE = "complete"
    PARTIAL = "partial"
    FAILED = "failed"


class Finding(BaseModel):
    finding_id: str
    pillar: Pillar
    severity: Severity
    resource_id: str
    resource_type: str
    title: str
    reasoning: str
    recommendation: str
    evidence: dict
    confidence: float = Field(ge=0.0, le=1.0)
    waf_pillar: str
    cis_control: Optional[str] = None


class ToolCall(BaseModel):
    tool_name: str
    params: dict
    result: dict
    latency_ms: int


class AuditTask(BaseModel):
    run_id: str
    tenant_id: str
    subscription_ids: list[str]
    pillar: Pillar
    prior_findings: list[Finding] = Field(default_factory=list)
    retry_instructions: Optional[str] = None


class PillarResult(BaseModel):
    run_id: str
    pillar: Pillar
    status: PillarStatus
    findings: list[Finding]
    tools_called: list[ToolCall]
    confidence_avg: float
    tokens_used: int = 0
    latency_ms: int = 0
    error: Optional[str] = None


class SynthesisRequest(BaseModel):
    run_id: str
    completed_pillars: list[Pillar]
    degraded_pillars: list[Pillar]
    pillar_results: list[PillarResult]
    prior_run: Optional[AuditRun] = None
    retry_instructions: Optional[str] = None


class CompoundFinding(BaseModel):
    finding_id: str
    severity: Severity
    source_findings: list[str]
    title: str
    reasoning: str
    recommendation: str


class AuditSummary(BaseModel):
    run_id: str
    health_score: float = Field(ge=0.0, le=100.0)
    findings: list[Finding]
    compound_findings: list[CompoundFinding]
    pillar_scores: dict[Pillar, float]


class AuditRun(BaseModel):
    run_id: str
    tenant_id: str
    timestamp: str
    summary: AuditSummary
    delta: Optional[dict] = None


class ReviewItem(BaseModel):
    item_id: str
    run_id: str
    tier: int
    layer: str
    reason: str
    data: dict
    status: str = "pending"
    reviewer_notes: str = ""


class RetryEvent(BaseModel):
    attempt: int
    reason: str
    instructions: str


class PillarRunMetadata(BaseModel):
    pillar: Pillar
    status: PillarStatus
    final_score: float
    retries_triggered: int
    retry_events: list[RetryEvent]
    tools_called_count: int
    redundant_tool_calls: int
    avg_finding_confidence: float
    missed_critical_count: int
    false_positive_count: int
    latency_ms: int
    tokens_used: int


class RunDashboard(BaseModel):
    run_id: str
    tenant_id: str
    timestamp: str
    overall_score: float
    delivered: bool
    flagged_for_review: bool
    flag_reasons: list[str]
    pillar_metadata: list[PillarRunMetadata]
    synthesis_score: float
    synthesis_retried: bool
    total_findings: int
    critical_findings: int
    low_confidence_findings: list[str]
    human_review_items: list[ReviewItem]


# Resolve forward references
SynthesisRequest.model_rebuild()
AuditRun.model_rebuild()
