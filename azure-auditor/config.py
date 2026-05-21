"""Environment configuration, Azure credentials, and feature flags."""

import os

from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

TENANT_ID = os.getenv("AZURE_TENANT_ID", "")
SUBSCRIPTION_IDS = [
    s.strip() for s in os.getenv("AZURE_SUBSCRIPTION_IDS", "").split(",") if s.strip()
]
AZURE_CREDENTIAL = DefaultAzureCredential()
EVAL_ENABLED = os.getenv("EVAL_ENABLED", "true").lower() == "true"
STUB_MODE = os.getenv("STUB_MODE", "false").lower() == "true"
if not STUB_MODE and not os.getenv("ANTHROPIC_API_KEY"):
    STUB_MODE = True

# Spec model id; pydantic-ai expects provider prefix
_raw_model = os.getenv("AGENT_MODEL", "claude-sonnet-4-20250514")
AGENT_MODEL = _raw_model if ":" in _raw_model else f"anthropic:{_raw_model}"

try:
    import logfire

    token = os.getenv("LOGFIRE_TOKEN")
    if token:
        logfire.configure(token=token)
    else:
        logfire.configure(send_to_logfire="if-token-present")
except Exception:
    pass
