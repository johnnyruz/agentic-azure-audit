"""Azure cost optimization tool stubs."""

def get_advisor_recommendations(subscription_id: str) -> list[dict]:
    """Retrieve Azure Advisor cost recommendations."""
    return [
        {
            "category": "Cost",
            "impact": "High",
            "shortDescription": "Resize underutilized VM",
            "resource_id": f"/subscriptions/{subscription_id}/resourceGroups/rg-prod/"
            "providers/Microsoft.Compute/virtualMachines/vm-idle-01",
            "potential_savings_usd": 450.0,
        }
    ]


def get_orphaned_resources(subscription_id: str) -> list[dict]:
    """Find unattached disks, unused public IPs, and idle resources."""
    return [
        {
            "resource_type": "Microsoft.Compute/disks",
            "resource_id": f"/subscriptions/{subscription_id}/resourceGroups/rg-prod/"
            "providers/Microsoft.Compute/disks/disk-unattached-01",
            "reason": "unattached",
            "monthly_cost_usd": 32.0,
        }
    ]


def get_reserved_instance_coverage(subscription_id: str) -> dict:
    """Summarize reserved instance / savings plan coverage."""
    return {
        "subscription_id": subscription_id,
        "compute_coverage_percent": 15.0,
        "recommendation": "Increase RI coverage for steady-state VMs",
    }


def get_budget_alerts(subscription_id: str) -> list[dict]:
    """Retrieve budget thresholds and alert status."""
    return [
        {
            "budget_name": "monthly-prod",
            "threshold_percent": 80,
            "current_spend_percent": 92,
            "subscription_id": subscription_id,
        }
    ]
