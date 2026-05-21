"""Reporter agent — consultant-grade markdown report."""

from __future__ import annotations

from config import STUB_MODE
from models.contracts import AuditSummary
from pydantic_ai import Agent

from agents.model import get_agent_model

REPORTER_SYSTEM_PROMPT = """
You are a technical consultant producing an Azure infrastructure audit report.

Format the AuditSummary into a structured report with:
- Executive Summary (2–3 sentences, business risk framing, non-technical)
- Overall Health Score with plain-language interpretation
- Critical Findings (prioritized, each with resource, risk, recommendation)
- Warning Findings (summarized by pillar)
- Remediation Backlog (ordered action list with estimated effort)
- Appendix (full finding details for technical readers)

Tone: professional, direct, consultant-grade.
Audience: mixed — executives and engineers will both read this.
Never introduce findings not present in the AuditSummary.
"""

reporter_agent = Agent(
    get_agent_model(),
    system_prompt=REPORTER_SYSTEM_PROMPT,
    output_type=str,
)


async def run_reporter(summary: AuditSummary) -> str:
    if STUB_MODE:
        from agents.stub_outputs import stub_report_markdown

        return stub_report_markdown(summary)
    result = await reporter_agent.run(summary.model_dump_json(indent=2))
    return result.output
