"""Tests for Pydantic data contracts."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "azure-auditor"))

from models.contracts import Finding, Pillar, Severity


def test_finding_model():
    f = Finding(
        finding_id="NET-001",
        pillar=Pillar.NETWORKING,
        severity=Severity.CRITICAL,
        resource_id="/subscriptions/x/resourceGroups/rg/providers/Microsoft.Network/networkSecurityGroups/nsg",
        resource_type="Microsoft.Network/networkSecurityGroups",
        title="Test finding",
        reasoning="Because evidence shows risk.",
        recommendation="Remove the permissive rule.",
        evidence={"sourceAddressPrefix": "0.0.0.0/0"},
        confidence=0.9,
        waf_pillar="Security",
    )
    assert f.pillar == Pillar.NETWORKING
    assert f.severity == Severity.CRITICAL
