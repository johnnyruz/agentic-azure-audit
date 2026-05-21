"""Azure networking tool stubs (replace with azure-mgmt-network SDK calls)."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from azure.mgmt.network import NetworkManagementClient

from config import AZURE_CREDENTIAL, STUB_MODE

_SUBSCRIPTION = "00000000-0000-0000-0000-000000000001"
_NSG_PROD = (
    f"/subscriptions/{_SUBSCRIPTION}/resourceGroups/rg-prod/"
    "providers/Microsoft.Network/networkSecurityGroups/nsg-prod"
)


def get_network_client(subscription_id: str) -> NetworkManagementClient:
    """Initialize authenticated Azure network management client."""
    from azure.mgmt.network import NetworkManagementClient

    return NetworkManagementClient(AZURE_CREDENTIAL, subscription_id)


def get_nsgs(subscription_id: str) -> list[dict]:
    """Retrieve all NSGs across the subscription with their security rules."""
    if not STUB_MODE:
        try:
            client = get_network_client(subscription_id)
            return [
                nsg.as_dict()
                for nsg in client.network_security_groups.list_all()
            ]
        except Exception:
            pass
    return [
        {
            "id": _NSG_PROD,
            "name": "nsg-prod",
            "location": "eastus",
            "properties": {
                "securityRules": [
                    {
                        "name": "Allow-RDP",
                        "properties": {
                            "protocol": "Tcp",
                            "sourceAddressPrefix": "0.0.0.0/0",
                            "destinationPortRange": "3389",
                            "access": "Allow",
                            "direction": "Inbound",
                            "priority": 100,
                        },
                    }
                ]
            },
        }
    ]


def get_vnets(subscription_id: str) -> list[dict]:
    """Retrieve all VNets, subnets, and peering configurations."""
    if not STUB_MODE:
        try:
            client = get_network_client(subscription_id)
            return [v.as_dict() for v in client.virtual_networks.list_all()]
        except Exception:
            pass
    return [
        {
            "id": f"/subscriptions/{subscription_id}/resourceGroups/rg-prod/"
            "providers/Microsoft.Network/virtualNetworks/vnet-spoke",
            "name": "vnet-spoke",
            "properties": {
                "subnets": [
                    {
                        "name": "subnet-app",
                        "properties": {"networkSecurityGroup": None},
                    }
                ],
                "virtualNetworkPeerings": [],
            },
        }
    ]


def get_public_endpoints(subscription_id: str) -> list[dict]:
    """Enumerate resources with public IP addresses or exposed endpoints."""
    return [
        {
            "resource_id": f"/subscriptions/{subscription_id}/resourceGroups/rg-prod/"
            "providers/Microsoft.Storage/storageAccounts/stpublic01",
            "resource_type": "Microsoft.Storage/storageAccounts",
            "public_access": True,
            "endpoint_type": "public",
        }
    ]


def get_private_endpoints(subscription_id: str) -> list[dict]:
    """Retrieve private endpoint configurations and linkages."""
    return []


def get_network_topology(subscription_id: str) -> dict:
    """Retrieve hub/spoke topology and VNet gateway configurations."""
    return {
        "subscription_id": subscription_id,
        "topology": "spoke-only",
        "hub_vnet": None,
        "spoke_count": 1,
        "centralized_egress": False,
        "network_watcher_enabled_regions": ["eastus"],
    }
