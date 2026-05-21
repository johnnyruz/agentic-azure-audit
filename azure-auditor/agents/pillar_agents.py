"""Six pillar agents and PILLAR_AGENTS registry."""

from __future__ import annotations

from config import STUB_MODE
from models.contracts import AuditTask, Pillar, PillarResult
from prompts.cost_prompt import COST_SYSTEM_PROMPT
from prompts.governance_prompt import GOVERNANCE_SYSTEM_PROMPT
from prompts.identity_prompt import IDENTITY_SYSTEM_PROMPT
from prompts.networking_prompt import NETWORKING_SYSTEM_PROMPT
from prompts.reliability_prompt import RELIABILITY_SYSTEM_PROMPT
from prompts.security_prompt import SECURITY_SYSTEM_PROMPT
from pydantic_ai import Agent, RunContext
from tools import (
    cost_tools,
    governance_tools,
    identity_tools,
    networking_tools,
    reliability_tools,
    security_tools,
)

from agents.model import get_agent_model

networking_agent = Agent(
    get_agent_model(),
    system_prompt=NETWORKING_SYSTEM_PROMPT,
    output_type=PillarResult,
)

identity_agent = Agent(
    get_agent_model(),
    system_prompt=IDENTITY_SYSTEM_PROMPT,
    output_type=PillarResult,
)

security_agent = Agent(
    get_agent_model(),
    system_prompt=SECURITY_SYSTEM_PROMPT,
    output_type=PillarResult,
)

cost_agent = Agent(
    get_agent_model(),
    system_prompt=COST_SYSTEM_PROMPT,
    output_type=PillarResult,
)

governance_agent = Agent(
    get_agent_model(),
    system_prompt=GOVERNANCE_SYSTEM_PROMPT,
    output_type=PillarResult,
)

reliability_agent = Agent(
    get_agent_model(),
    system_prompt=RELIABILITY_SYSTEM_PROMPT,
    output_type=PillarResult,
)


def _task_prompt(task: AuditTask) -> str:
    return task.model_dump_json(indent=2)


@networking_agent.tool
async def fetch_nsgs(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return networking_tools.get_nsgs(subscription_id)


@networking_agent.tool
async def fetch_vnets(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return networking_tools.get_vnets(subscription_id)


@networking_agent.tool
async def fetch_public_endpoints(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return networking_tools.get_public_endpoints(subscription_id)


@networking_agent.tool
async def fetch_private_endpoints(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return networking_tools.get_private_endpoints(subscription_id)


@networking_agent.tool
async def fetch_network_topology(ctx: RunContext[None], subscription_id: str) -> dict:
    return networking_tools.get_network_topology(subscription_id)


@identity_agent.tool
async def fetch_role_assignments(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return identity_tools.get_role_assignments(subscription_id)


@identity_agent.tool
async def fetch_privileged_identities(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return identity_tools.get_privileged_identities(subscription_id)


@identity_agent.tool
async def fetch_conditional_access(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return identity_tools.get_conditional_access_policies(subscription_id)


@identity_agent.tool
async def fetch_service_principals(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return identity_tools.get_service_principals(subscription_id)


@identity_agent.tool
async def fetch_mfa_status(ctx: RunContext[None], subscription_id: str) -> dict:
    return identity_tools.get_mfa_status(subscription_id)


@security_agent.tool
async def fetch_defender_plans(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return security_tools.get_defender_plans(subscription_id)


@security_agent.tool
async def fetch_secure_score(ctx: RunContext[None], subscription_id: str) -> dict:
    return security_tools.get_secure_score(subscription_id)


@security_agent.tool
async def fetch_policy_compliance(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return security_tools.get_policy_compliance(subscription_id)


@security_agent.tool
async def fetch_security_alerts(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return security_tools.get_security_alerts(subscription_id)


@security_agent.tool
async def fetch_diagnostic_settings(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return security_tools.get_diagnostic_settings(subscription_id)


@cost_agent.tool
async def fetch_advisor_recommendations(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return cost_tools.get_advisor_recommendations(subscription_id)


@cost_agent.tool
async def fetch_orphaned_resources(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return cost_tools.get_orphaned_resources(subscription_id)


@cost_agent.tool
async def fetch_reserved_instance_coverage(ctx: RunContext[None], subscription_id: str) -> dict:
    return cost_tools.get_reserved_instance_coverage(subscription_id)


@cost_agent.tool
async def fetch_budget_alerts(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return cost_tools.get_budget_alerts(subscription_id)


@governance_agent.tool
async def fetch_resource_tags(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return governance_tools.get_resource_tags(subscription_id)


@governance_agent.tool
async def fetch_naming_conventions(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return governance_tools.get_naming_conventions(subscription_id)


@governance_agent.tool
async def fetch_management_groups(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return governance_tools.get_management_groups(subscription_id)


@governance_agent.tool
async def fetch_policy_assignments(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return governance_tools.get_policy_assignments(subscription_id)


@reliability_agent.tool
async def fetch_availability_zones(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return reliability_tools.get_availability_zones(subscription_id)


@reliability_agent.tool
async def fetch_backup_coverage(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return reliability_tools.get_backup_coverage(subscription_id)


@reliability_agent.tool
async def fetch_sla_configurations(ctx: RunContext[None], subscription_id: str) -> list[dict]:
    return reliability_tools.get_sla_configurations(subscription_id)


@reliability_agent.tool
async def fetch_site_recovery_status(ctx: RunContext[None], subscription_id: str) -> dict:
    return reliability_tools.get_site_recovery_status(subscription_id)


PILLAR_AGENTS = {
    Pillar.NETWORKING: networking_agent,
    Pillar.IDENTITY: identity_agent,
    Pillar.SECURITY: security_agent,
    Pillar.COST: cost_agent,
    Pillar.GOVERNANCE: governance_agent,
    Pillar.RELIABILITY: reliability_agent,
}


async def run_pillar_agent(task: AuditTask) -> PillarResult:
    """Run a pillar agent (or stub) and return PillarResult."""
    if STUB_MODE:
        from agents.stub_outputs import stub_pillar_result

        return stub_pillar_result(task)
    agent = PILLAR_AGENTS[task.pillar]
    result = await agent.run(_task_prompt(task))
    return result.output
