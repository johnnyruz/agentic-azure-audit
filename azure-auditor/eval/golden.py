"""Hand-curated reference findings for regression testing."""

_SUBSCRIPTION = "00000000-0000-0000-0000-000000000001"
_NSG_PROD = (
    f"/subscriptions/{_SUBSCRIPTION}/resourceGroups/rg-prod/"
    "providers/Microsoft.Network/networkSecurityGroups/nsg-prod"
)

GOLDEN_NETWORKING = [
    {
        "title": "RDP exposed to internet on nsg-prod",
        "severity": "critical",
        "resource_id": _NSG_PROD,
        "evidence_key": "securityRules[name=Allow-RDP].sourceAddressPrefix",
        "expected_value": "0.0.0.0/0",
    },
    {
        "title": "Subnet without NSG attachment",
        "severity": "warning",
        "resource_id": f"/subscriptions/{_SUBSCRIPTION}/resourceGroups/rg-prod/"
        "providers/Microsoft.Network/virtualNetworks/vnet-spoke/subnets/subnet-app",
        "evidence_key": "networkSecurityGroup",
        "expected_value": None,
    },
]

GOLDEN_IDENTITY = [
    {
        "title": "Privileged identity without MFA",
        "severity": "critical",
        "resource_id": f"/subscriptions/{_SUBSCRIPTION}/providers/Microsoft.Authorization/"
        "roleAssignments/owner-break-glass",
        "evidence_key": "mfaRegistered",
        "expected_value": False,
    },
]

GOLDEN_SECURITY = [
    {
        "title": "Diagnostic settings not configured on NSG",
        "severity": "warning",
        "resource_id": _NSG_PROD,
        "evidence_key": "diagnostic_settings_configured",
        "expected_value": False,
    },
]

GOLDEN_COMPOUND_FINDINGS = [
    {
        "title": "Data exfiltration risk — public storage + permissive SAS",
        "severity": "critical",
        "source_pillars": ["networking", "identity"],
        "source_finding_titles": [
            "RDP exposed to internet on nsg-prod",
            "Privileged identity without MFA",
        ],
    },
]

GOLDEN_DATASET = {
    "pillars": {
        "networking": GOLDEN_NETWORKING,
        "identity": GOLDEN_IDENTITY,
        "security": GOLDEN_SECURITY,
        "cost": [],
        "governance": [],
        "reliability": [],
    },
    "compound_findings": GOLDEN_COMPOUND_FINDINGS,
}


def golden_for_pillar(pillar_name: str) -> list[dict]:
    return GOLDEN_DATASET["pillars"].get(pillar_name, [])
