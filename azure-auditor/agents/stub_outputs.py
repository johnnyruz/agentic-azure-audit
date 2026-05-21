"""Deterministic pillar/synthesis outputs for STUB_MODE (no LLM required)."""

from __future__ import annotations

import time

from models.contracts import (
    AuditSummary,
    AuditTask,
    CompoundFinding,
    Finding,
    Pillar,
    PillarResult,
    PillarStatus,
    Severity,
    SynthesisRequest,
    ToolCall,
)
from tools import identity_tools, networking_tools, security_tools

_SUBSCRIPTION = "00000000-0000-0000-0000-000000000001"


def _net_finding() -> Finding:
    nsg = networking_tools.get_nsgs(_SUBSCRIPTION)[0]
    rule = nsg["properties"]["securityRules"][0]
    return Finding(
        finding_id="NET-003",
        pillar=Pillar.NETWORKING,
        severity=Severity.CRITICAL,
        resource_id=nsg["id"],
        resource_type="Microsoft.Network/networkSecurityGroups",
        title="RDP exposed to internet on nsg-prod",
        reasoning=(
            "Inbound NSG rule Allow-RDP permits TCP 3389 from 0.0.0.0/0, exposing "
            "management port to the public internet."
        ),
        recommendation=(
            "Remove inbound rule allowing TCP 3389 from 0.0.0.0/0 on nsg-prod; "
            "replace with JIT access via Microsoft Defender for Cloud."
        ),
        evidence={
            "securityRules[name=Allow-RDP].sourceAddressPrefix": rule["properties"][
                "sourceAddressPrefix"
            ],
            "securityRules[name=Allow-RDP].destinationPortRange": rule["properties"][
                "destinationPortRange"
            ],
        },
        confidence=0.95,
        waf_pillar="Security",
        cis_control="CIS 6.4",
    )


def _identity_finding() -> Finding:
    priv = identity_tools.get_privileged_identities(_SUBSCRIPTION)[0]
    return Finding(
        finding_id="IDN-001",
        pillar=Pillar.IDENTITY,
        severity=Severity.CRITICAL,
        resource_id=f"/subscriptions/{_SUBSCRIPTION}/providers/Microsoft.Authorization/roleAssignments/owner-break-glass",
        resource_type="Microsoft.Authorization/roleAssignments",
        title="Privileged identity without MFA",
        reasoning="Break-glass account holds Global Administrator without MFA registration.",
        recommendation="Enforce MFA via conditional access for all privileged roles.",
        evidence={"mfaRegistered": priv["mfaRegistered"], "roles": priv["roles"]},
        confidence=0.92,
        waf_pillar="Security",
        cis_control="CIS 1.1",
    )


def _security_finding() -> Finding:
    diag = security_tools.get_diagnostic_settings(_SUBSCRIPTION)[0]
    return Finding(
        finding_id="SEC-002",
        pillar=Pillar.SECURITY,
        severity=Severity.WARNING,
        resource_id=diag["resource_id"],
        resource_type="Microsoft.Network/networkSecurityGroups",
        title="Diagnostic settings not configured on NSG",
        reasoning=(
            "NSG lacks diagnostic settings; security events are not exported to Log Analytics."
        ),
        recommendation=(
            "Enable diagnostic settings on nsg-prod for NSG flow and rule counters."
        ),
        evidence={"diagnostic_settings_configured": diag["diagnostic_settings_configured"]},
        confidence=0.88,
        waf_pillar="Security",
    )


def stub_pillar_result(task: AuditTask) -> PillarResult:
    """Produce a deterministic PillarResult aligned with golden dataset."""
    start = time.perf_counter()
    findings_map: dict[Pillar, list[Finding]] = {
        Pillar.NETWORKING: [_net_finding()],
        Pillar.IDENTITY: [_identity_finding()],
        Pillar.SECURITY: [_security_finding()],
        Pillar.COST: [],
        Pillar.GOVERNANCE: [],
        Pillar.RELIABILITY: [],
    }
    findings = findings_map.get(task.pillar, [])
    tools_called: list[ToolCall] = []
    if task.pillar == Pillar.NETWORKING:
        for sub_id in task.subscription_ids or [_SUBSCRIPTION]:
            nsgs = networking_tools.get_nsgs(sub_id)
            tools_called.append(
                ToolCall(
                    tool_name="fetch_nsgs",
                    params={"subscription_id": sub_id},
                    result={"count": len(nsgs)},
                    latency_ms=12,
                )
            )
    conf = sum(f.confidence for f in findings) / len(findings) if findings else 1.0
    elapsed = int((time.perf_counter() - start) * 1000)
    return PillarResult(
        run_id=task.run_id,
        pillar=task.pillar,
        status=PillarStatus.COMPLETE,
        findings=findings,
        tools_called=tools_called,
        confidence_avg=conf,
        tokens_used=0,
        latency_ms=elapsed,
    )


def stub_audit_summary(request: SynthesisRequest) -> AuditSummary:
    """Synthesize stub findings into an AuditSummary with compound risk."""
    all_findings: list[Finding] = []
    pillar_scores: dict[Pillar, float] = {}
    for pr in request.pillar_results:
        all_findings.extend(pr.findings)
        pillar_scores[pr.pillar] = 70.0 if pr.findings else 95.0

    compound = CompoundFinding(
        finding_id="CMP-001",
        severity=Severity.CRITICAL,
        source_findings=["NET-003", "IDN-001"],
        title="Data exfiltration risk — public storage + permissive SAS",
        reasoning=(
            "Public storage endpoint combined with privileged identity lacking MFA "
            "creates compound exfiltration and takeover risk."
        ),
        recommendation=(
            "Restrict storage public access, enforce private endpoints, and enable MFA "
            "for all privileged roles immediately."
        ),
    )
    critical_count = sum(1 for f in all_findings if f.severity == Severity.CRITICAL)
    health = max(35.0, 100.0 - critical_count * 18.0)
    return AuditSummary(
        run_id=request.run_id,
        health_score=health,
        findings=all_findings,
        compound_findings=[compound],
        pillar_scores=pillar_scores,
    )


def _format_critical_findings(findings: list[Finding]) -> str:
    if not findings:
        return "- None"
    lines = [f"- **{f.title}** ({f.resource_id}): {f.recommendation}" for f in findings]
    return "\n".join(lines)


def stub_report_markdown(summary: AuditSummary) -> str:
    """Consultant-grade report stub for STUB_MODE."""
    critical = [f for f in summary.findings if f.severity == Severity.CRITICAL]
    return f"""# Azure Infrastructure Audit Report

## Executive Summary
The tenant audit identified {len(critical)} critical issues requiring immediate remediation.
Overall health score: **{summary.health_score:.0f}/100**.

## Critical Findings
{_format_critical_findings(critical)}

## Compound Risks
{chr(10).join(f"- **{c.title}**: {c.recommendation}" for c in summary.compound_findings)}

## Remediation Backlog
1. Remediate critical networking and identity findings
2. Enable diagnostic settings on security resources
3. Address compound cross-pillar risks

---
*Report ID: {summary.run_id}*
"""
