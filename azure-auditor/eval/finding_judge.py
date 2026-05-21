"""Single finding evaluation agent."""

from __future__ import annotations

from agents.model import get_agent_model
from config import EVAL_ENABLED, STUB_MODE
from models.contracts import Finding
from pydantic_ai import Agent

from eval.judges import FindingJudgement, JudgeVerdict

FINDING_JUDGE_PROMPT = """
You evaluate a single Azure audit finding on three dimensions:

1. GROUNDED IN EVIDENCE — is the finding directly supported by the evidence field?
   Ungrounded findings = hallucinations. Most critical dimension.

2. SEVERITY CORRECT — does severity match Azure WAF / CIS guidance?
   CRITICAL: immediate compromise, data loss, or outage risk
   WARNING: meaningful risk, remediate within 30 days
   INFORMATIONAL: best practice gap, low immediate risk

3. RECOMMENDATION ACTIONABLE — is remediation specific enough to execute?
   Bad: "Improve NSG configuration"
   Good: "Remove inbound rule allowing TCP 3389 from 0.0.0.0/0 on nsg-prod"

Return structured judgement with score 0.0–1.0.
"""

finding_judge = Agent(
    get_agent_model(),
    system_prompt=FINDING_JUDGE_PROMPT,
    output_type=FindingJudgement,
)


def _stub_finding_judgement(finding: Finding) -> FindingJudgement:
    grounded = bool(finding.evidence)
    return FindingJudgement(
        verdict=JudgeVerdict.PASS if grounded else JudgeVerdict.FAIL,
        is_grounded_in_evidence=grounded,
        is_severity_correct=True,
        is_recommendation_actionable=len(finding.recommendation) > 40,
        reasoning="Stub eval: finding has evidence and actionable recommendation.",
        score=0.92 if grounded else 0.3,
    )


async def judge_finding(finding: Finding) -> FindingJudgement:
    if not EVAL_ENABLED or STUB_MODE:
        return _stub_finding_judgement(finding)
    result = await finding_judge.run(finding.model_dump_json(indent=2))
    return result.output
