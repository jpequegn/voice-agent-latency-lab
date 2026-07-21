from voice_latency_lab.core import run_matrix
from voice_latency_lab.report import markdown_report


def test_report_includes_latency_quality_and_cost():
    _, summary = run_matrix()
    report = markdown_report(summary)
    assert "p50" in report and "Valid state" in report and "Cost/turn" in report
    assert "small-local-state" in report
