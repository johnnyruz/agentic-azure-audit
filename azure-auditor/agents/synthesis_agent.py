"""Synthesis agent — deduplication, compound risks, health scoring."""

from __future__ import annotations

from config import STUB_MODE
from models.contracts import AuditSummary, SynthesisRequest
from pydantic_ai import Agent

from agents.model import get_agent_model

SYNTHESIS_SYSTEM_PROMPT = """
You are an Azure security analyst synthesizing findings from a multi-pillar tenant audit.

Your job:
1. Deduplicate findings referencing the same resource and root cause
2. Identify compound risks — combinations that together represent higher severity
3. Score each pillar and produce an overall health score (0–100)
4. Prioritize remediation backlog: compound criticals first, then single-pillar criticals

Compound risk patterns to detect:
- Public endpoint + permissive auth → data exfiltration risk (escalate to CRITICAL)
- Missing MFA + overprivileged role → identity compromise risk (escalate to CRITICAL)
- No diagnostic logging + permissive NSG → blind spot risk (escalate to WARNING)
- Expired credentials + public endpoint → immediate remediation required

For findings from degraded_pillars: reduce confidence by 0.2, flag in reasoning.
Never invent findings not present in the source pillar results.
If retry_instructions are present, address them specifically.
"""

synthesis_agent = Agent(
    get_agent_model(),
    system_prompt=SYNTHESIS_SYSTEM_PROMPT,
    output_type=AuditSummary,
)


async def run_synthesis(request: SynthesisRequest) -> AuditSummary:
    if STUB_MODE:
        from agents.stub_outputs import stub_audit_summary

        return stub_audit_summary(request)
    result = await synthesis_agent.run(request.model_dump_json(indent=2))
    return result.output
