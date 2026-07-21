# Voice Agent Latency Lab

## What it does

This local Python lab runs deterministic synthetic ten-turn voice-agent experiments. It records STT partial/final, LLM time-to-first-token/completion, TTS first/full audio, network, total-turn latency, state-transition validity, correction quality, interruption handling, and cost per turn. It compares local/hosted, small/workhorse/frontier, streaming/batch, and `direct_llm` versus `state_machine` controller routes.

The finite controller owns introduce, prompt, assess, remediate, advance, and wrap transitions. An invalid transition raises an error instead of allowing language output to silently advance the workflow.

## Run it

```bash
uv sync --all-groups
PYTHONPATH=src uv run voice-latency-lab --output-dir reports
cat reports/report.md
```

## Typical use

Run the same fixture script through every route, read p50/p95 total latency beside state validity, quality, failures, and cost, then identify the largest stage bottleneck. Treat the results as a controlled harness comparison, not a general model benchmark.

## Potential extensions

- Replace synthetic stage values with recorded event timestamps from a consented test rig.
- Add audio fixtures and redacted transcripts only after an explicit retention policy.
- Add interruption and barge-in scenario generators.
- Connect a real state machine and schema validator to the route adapters.

## Innovative uses

- Use it as a release gate: reject a voice workflow when p95, invalid-transition rate, or cost exceeds a declared experience budget.
- Compare a fast small conversational model plus guarded reasoning worker against an expensive direct route.
- Build scenario-specific budgets for spoken triage, tutoring, coaching, and customer support rather than optimizing a single aggregate latency number.
