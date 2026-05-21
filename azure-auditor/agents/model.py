"""Agent model selection — TestModel in stub mode, Anthropic or Azure OpenAI otherwise."""

from config import AGENT_MODEL, STUB_MODE


def get_agent_model():
    if STUB_MODE:
        from pydantic_ai.models.test import TestModel

        return TestModel()
    # AGENT_MODEL is e.g. anthropic:claude-sonnet-4-20250514 or azure:gpt-4o
    return AGENT_MODEL
