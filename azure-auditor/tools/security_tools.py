"""Azure security / Defender / policy tool stubs."""

from config import STUB_MODE


def get_defender_plans(subscription_id: str) -> list[dict]:
    """Retrieve Microsoft Defender for Cloud plan status per resource type."""
    return [
        {
            "name": "VirtualMachines",
            "pricingTier": "Free" if STUB_MODE else "Standard",
            "subscription_id": subscription_id,
        },
        {
            "name": "SqlServers",
            "pricingTier": "Free",
            "subscription_id": subscription_id,
        },
    ]


def get_secure_score(subscription_id: str) -> dict:
    """Retrieve secure score and control compliance summary."""
    return {
        "subscription_id": subscription_id,
        "current_score": 42.5,
        "max_score": 100.0,
        "unhealthy_controls": 18,
    }


def get_policy_compliance(subscription_id: str) -> list[dict]:
    """List policy assignment compliance states."""
    return [
        {
            "policyDefinitionName": "Audit diagnostic settings",
            "complianceState": "NonCompliant",
            "resourceCount": 12,
            "subscription_id": subscription_id,
        }
    ]


def get_security_alerts(subscription_id: str) -> list[dict]:
    """Retrieve active security alerts from Defender."""
    return [
        {
            "alertDisplayName": "Suspicious RDP connection",
            "severity": "High",
            "status": "Active",
            "subscription_id": subscription_id,
        }
    ]


def get_diagnostic_settings(subscription_id: str) -> list[dict]:
    """Enumerate diagnostic settings coverage for key resources."""
    return [
        {
            "resource_id": f"/subscriptions/{subscription_id}/resourceGroups/rg-prod/"
            "providers/Microsoft.Network/networkSecurityGroups/nsg-prod",
            "diagnostic_settings_configured": False,
        }
    ]
