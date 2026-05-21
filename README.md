# Azure Infrastructure Auditor

Multi-agent Azure tenant infrastructure auditor built with Pydantic AI. Audits six security/governance pillars, synthesizes findings, runs an eval framework with retry loops, and produces a consultant-grade report with human-in-the-loop review tiers.

## Quick start

```bash
source .venv/bin/activate
pip install -r requirements.txt
cp azure-auditor/.env.example azure-auditor/.env
# Live agents: set ANTHROPIC_API_KEY (default) or Azure OpenAI vars (AGENT_PROVIDER=azure)
# Leave credentials unset to run in STUB_MODE
cd azure-auditor && python main.py
```

## Layout

See `azure-auditor/` for agents, tools, prompts, models, eval, and review modules.

## Development

```bash
ruff check azure-auditor tests
pytest
```
