# AGENTS.md

## Cursor Cloud specific instructions

- This is a Python project (Python 3.12). The virtual environment lives at `.venv/` in the repo root.
- Activate it with `source .venv/bin/activate` before running any Python commands.
- **Lint:** `ruff check .` (and `ruff format --check .` for formatting)
- **Test:** `pytest`
- **Run auditor (stub, no API key):** `cd azure-auditor && python main.py`
- **Run auditor (live Anthropic):** `ANTHROPIC_API_KEY` in `azure-auditor/.env` (default `AGENT_PROVIDER=anthropic`)
- **Run auditor (live Azure OpenAI):** `AGENT_PROVIDER=azure`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_DEPLOYMENT` in `.env`
- Dependencies: `pip install -r requirements.txt`
