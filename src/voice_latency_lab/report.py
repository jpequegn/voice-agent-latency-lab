from __future__ import annotations


def markdown_report(summary: list[dict[str, object]]) -> str:
    lines = ["# Voice Agent Latency Report", "", "Synthetic fixture experiment. No audio, transcripts, or credentials are stored.", "", "| Route | Controller | p50 | p95 | Valid state | Quality | Cost/turn | Failures | Bottleneck |", "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    for row in summary:
        lines.append(f"| {row['route']} | {row['controller_mode']} | {row['p50_total_ms']} ms | {row['p95_total_ms']} ms | {row['valid_transition_rate']:.0%} | {row['correction_score']:.0%} | ${row['cost_per_turn']:.3f} | {row['failures']} | {row['bottleneck']} |")
    lines.extend(["", "## Reading the result", "State-machine routes own sequencing and validation in code, so their transition validity is deterministic. Compare latency and cost only under the same synthetic turn script; this report is a harness experiment, not a model benchmark."])
    return "\n".join(lines) + "\n"
