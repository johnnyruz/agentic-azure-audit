"""Azure reliability / backup tool stubs."""

def get_availability_zones(subscription_id: str) -> list[dict]:
    """Check VM and PaaS zone redundancy configuration."""
    return [
        {
            "resource_id": f"/subscriptions/{subscription_id}/resourceGroups/rg-prod/"
            "providers/Microsoft.Compute/virtualMachines/vm-single-zone",
            "zones": None,
            "sku": "Standard_D2s_v3",
        }
    ]


def get_backup_coverage(subscription_id: str) -> list[dict]:
    """Retrieve Recovery Services vault backup item coverage."""
    return [
        {
            "vault_name": "rsv-prod",
            "protected_items": 4,
            "unprotected_vms": [
                f"/subscriptions/{subscription_id}/resourceGroups/rg-prod/"
                "providers/Microsoft.Compute/virtualMachines/vm-no-backup"
            ],
        }
    ]


def get_sla_configurations(subscription_id: str) -> list[dict]:
    """Summarize SLA-relevant SKU choices (single-region, basic tier)."""
    return [
        {
            "resource_type": "Microsoft.Sql/servers/databases",
            "sku": "Basic",
            "zone_redundant": False,
            "subscription_id": subscription_id,
        }
    ]


def get_site_recovery_status(subscription_id: str) -> dict:
    """Retrieve ASR replication health summary."""
    return {
        "subscription_id": subscription_id,
        "replicated_items": 0,
        "protected_vms": 0,
        "replication_health": "NotConfigured",
    }
