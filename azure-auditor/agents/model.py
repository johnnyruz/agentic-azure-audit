"""Agent model selection — TestModel in stub mode, Anthropic otherwise."""

from config import AGENT_MODEL, STUB_MODE


def get_agent_model():
    if STUB_MODE:
        from pydantic_ai.models.test import TestModel

        return TestModel()
    return AGENT_MODEL
