from __future__ import annotations

import argparse
import json
from pathlib import Path

from .core import records_json, run_matrix
from .report import markdown_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Run deterministic voice-agent latency experiments.")
    parser.add_argument("--output-dir", default="reports")
    parser.add_argument("--turns", type=int, default=10)
    args = parser.parse_args()
    records, summary = run_matrix(args.turns)
    destination = Path(args.output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "measurements.json").write_text(json.dumps(records_json(records), indent=2) + "\n")
    (destination / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (destination / "report.md").write_text(markdown_report(summary))
    print(destination / "report.md")
