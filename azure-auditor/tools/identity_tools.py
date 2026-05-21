"""Azure identity / RBAC tool stubs."""

from __future__ import annotations

from config import STUB_MODE

_SUBSCRIPTION = "00000000-0000-0000-0000-000000000001"


def get_role_assignments(subscription_id: str) -> list[dict]:
    """Retrieve RBAC role assignments for the subscription."""
    return [
        {
            "principalId": "user-admin-01",
            "roleDefinitionName": "Owner",
            "scope": f"/subscriptions/{subscription_id}",
            "principalType": "User",
        }
    ]


def get_privileged_identities(subscription_id: str) -> list[dict]:
    """List identities with privileged directory or subscription roles."""
    return [
        {
            "displayName": "break-glass-admin",
            "roles": ["Global Administrator", "Owner"],
            "mfaRegistered": False,
            "subscription_id": subscription_id,
        }
    ]


def get_conditional_access_policies(subscription_id: str) -> list[dict]:
    """Retrieve conditional access policy configurations."""
    if STUB_MODE:
        return [{"displayName": "Require MFA for admins", "state": "disabled"}]
    return []


def get_service_principals(subscription_id: str) -> list[dict]:
    """List service principals and credential expiry status."""
    return [
        {
            "displayName": "sp-legacy-app",
            "appId": "app-legacy-001",
            "passwordCredentials": [
                {"endDateTime": "2024-01-01T00:00:00Z", "displayName": "primary"}
            ],
        }
    ]


def get_mfa_status(subscription_id: str) -> dict:
    """Summarize MFA registration coverage for privileged users."""
    return {
        "subscription_id": subscription_id,
        "privileged_users_total": 3,
        "privileged_users_without_mfa": 1,
        "coverage_percent": 66.7,
    }
