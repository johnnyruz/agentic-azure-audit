"""Environment configuration, Azure credentials, and feature flags."""

import os
from enum import Enum

from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()


class AgentProvider(str, Enum):
    ANTHROPIC = "anthropic"
    AZURE = "azure"


TENANT_ID = os.getenv("AZURE_TENANT_ID", "")
SUBSCRIPTION_IDS = [
    s.strip() for s in os.getenv("AZURE_SUBSCRIPTION_IDS", "").split(",") if s.strip()
]
AZURE_CREDENTIAL = DefaultAzureCredential()
EVAL_ENABLED = os.getenv("EVAL_ENABLED", "true").lower() == "true"

# Azure OpenAI (pydantic-ai `azure:<deployment>` — uses AZURE_OPENAI_* env vars)
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "")
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "")
AZURE_OPENAI_API_VERSION = os.getenv(
    "OPENAI_API_VERSION", os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21")
)
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")

# LLM provider: anthropic | azure (overridden if AGENT_MODEL includes a provider prefix)
AGENT_PROVIDER = os.getenv("AGENT_PROVIDER", AgentProvider.ANTHROPIC.value).lower().strip()
AGENT_MODEL_RAW = os.getenv("AGENT_MODEL", "").strip()

DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-4-20250514"


def resolve_agent_provider() -> str:
    """Return provider id from AGENT_MODEL prefix or AGENT_PROVIDER."""
    if AGENT_MODEL_RAW and ":" in AGENT_MODEL_RAW:
        return AGENT_MODEL_RAW.split(":", 1)[0].lower()
    return AGENT_PROVIDER


def resolve_agent_model() -> str:
    """Build pydantic-ai model string: anthropic:<model> or azure:<deployment>."""
    if AGENT_MODEL_RAW and ":" in AGENT_MODEL_RAW:
        return AGENT_MODEL_RAW
    provider = resolve_agent_provider()
    if provider == AgentProvider.AZURE.value:
        deployment = AGENT_MODEL_RAW or AZURE_OPENAI_DEPLOYMENT
        return f"azure:{deployment}"
    model = AGENT_MODEL_RAW or DEFAULT_ANTHROPIC_MODEL
    return f"anthropic:{model}"


def has_live_agent_credentials(provider: str | None = None) -> bool:
    """True when credentials exist for the configured LLM provider."""
    provider = provider or resolve_agent_provider()
    if provider == AgentProvider.AZURE.value:
        return bool(AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY)
    return bool(os.getenv("ANTHROPIC_API_KEY"))


AGENT_MODEL = resolve_agent_model()
RESOLVED_AGENT_PROVIDER = resolve_agent_provider()

STUB_MODE = os.getenv("STUB_MODE", "false").lower() == "true"
if not STUB_MODE and not has_live_agent_credentials(RESOLVED_AGENT_PROVIDER):
    STUB_MODE = True

try:
    import logfire

    token = os.getenv("LOGFIRE_TOKEN")
    if token:
        logfire.configure(token=token)
    else:
        logfire.configure(send_to_logfire="if-token-present")
except Exception:
    pass
