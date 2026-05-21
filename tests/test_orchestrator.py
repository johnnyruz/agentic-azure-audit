"""Tests for orchestrator proceed policy and stub pipeline."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "azure-auditor"))

import os

os.environ["STUB_MODE"] = "true"

from agents.orchestrator import build_synthesis_request, evaluate_proceed_policy, run_all_pillars
from agents.stub_outputs import stub_audit_summary
from models.contracts import AuditTask, Pillar, PillarStatus


def test_evaluate_proceed_policy_complete():
    results = asyncio.run(
        run_all_pillars(
            AuditTask(
                run_id="test-run",
                tenant_id="t1",
                subscription_ids=["sub1"],
                pillar=Pillar.NETWORKING,
            )
        )
    )
    assert len(results) == 6
    should_proceed, _ = evaluate_proceed_policy(results)
    assert should_proceed
    assert all(r.status == PillarStatus.COMPLETE for r in results)


def test_stub_synthesis():
    results = asyncio.run(
        run_all_pillars(
            AuditTask(
                run_id="test-run",
                tenant_id="t1",
                subscription_ids=["sub1"],
                pillar=Pillar.NETWORKING,
            )
        )
    )
    req = build_synthesis_request("test-run", results, [])
    summary = stub_audit_summary(req)
    assert summary.health_score > 0
    assert len(summary.findings) >= 1
