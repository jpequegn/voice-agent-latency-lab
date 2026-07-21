# Voice Agent Latency Lab

Deterministic synthetic-fixture experiments for STT, LLM, TTS, network, and total voice-turn budgets, including direct-model and state-machine-controlled routes.

```bash
uv sync --all-groups
PYTHONPATH=src uv run voice-latency-lab --output-dir reports
```

Run `uv run pytest` and `uv run ruff check .` to verify.
A deterministic voice-agent latency and harness-quality experiment lab
