"""Azure governance tool stubs."""

def get_resource_tags(subscription_id: str) -> list[dict]:
    """List resources missing required tags."""
    return [
        {
            "resource_id": f"/subscriptions/{subscription_id}/resourceGroups/rg-prod/"
            "providers/Microsoft.Compute/virtualMachines/vm-untagged",
            "tags": {},
            "missing_required": ["Environment", "Owner", "CostCenter"],
        }
    ]


def get_naming_conventions(subscription_id: str) -> list[dict]:
    """Detect resources violating naming standards."""
    return [
        {
            "resource_id": f"/subscriptions/{subscription_id}/resourceGroups/BadName_RG",
            "resource_name": "BadName_RG",
            "violation": "resource group name must be lowercase kebab-case",
        }
    ]


def get_management_groups(subscription_id: str) -> list[dict]:
    """Retrieve management group hierarchy and policy inheritance."""
    return [
        {
            "name": "mg-root",
            "display_name": "Tenant Root",
            "children": ["mg-prod", "mg-nonprod"],
            "subscription_id": subscription_id,
        }
    ]


def get_policy_assignments(subscription_id: str) -> list[dict]:
    """List policy assignments at subscription scope."""
    return [
        {
            "name": "require-tags",
            "displayName": "Require standard tags",
            "enforcementMode": "Default",
            "subscription_id": subscription_id,
        }
    ]
