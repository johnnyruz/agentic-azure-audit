"""Tests for LLM provider / model resolution."""

import importlib
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "azure-auditor"))


def _reload_config(**env: str):
    for key in (
        "AGENT_PROVIDER",
        "AGENT_MODEL",
        "ANTHROPIC_API_KEY",
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_API_KEY",
        "AZURE_OPENAI_DEPLOYMENT",
        "STUB_MODE",
    ):
        os.environ.pop(key, None)
    os.environ.update(env)
    import config

    importlib.reload(config)
    return config


def test_default_anthropic_model():
    cfg = _reload_config(ANTHROPIC_API_KEY="sk-test")
    assert cfg.AGENT_MODEL == "anthropic:claude-sonnet-4-20250514"
    assert cfg.RESOLVED_AGENT_PROVIDER == "anthropic"


def test_azure_provider_model():
    cfg = _reload_config(
        AGENT_PROVIDER="azure",
        AZURE_OPENAI_ENDPOINT="https://example.openai.azure.com/",
        AZURE_OPENAI_API_KEY="key",
        AZURE_OPENAI_DEPLOYMENT="my-gpt-4o",
    )
    assert cfg.AGENT_MODEL == "azure:my-gpt-4o"
    assert cfg.RESOLVED_AGENT_PROVIDER == "azure"
    assert cfg.has_live_agent_credentials("azure")


def test_agent_model_explicit_prefix():
    cfg = _reload_config(
        AGENT_MODEL="azure:gpt-4.1",
        AZURE_OPENAI_ENDPOINT="https://example.openai.azure.com/",
        AZURE_OPENAI_API_KEY="key",
    )
    assert cfg.AGENT_MODEL == "azure:gpt-4.1"
    assert cfg.RESOLVED_AGENT_PROVIDER == "azure"


def test_stub_without_credentials():
    cfg = _reload_config()
    assert cfg.STUB_MODE is True
