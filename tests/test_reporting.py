from secmind.reporting import render_markdown, render_sarif
from secmind.schemas import AgentReport, Evidence, Finding, RunStatus


def report() -> AgentReport:
    evidence = Evidence(evidence_id="evidence-1", source="tool", summary="proof")
    finding = Finding(
        rule_id="RULE-1",
        severity="HIGH",
        confidence="HIGH",
        path="app.py",
        line=7,
        title="Unsafe behavior",
        description="Unsafe behavior was detected.",
        remediation="Use the safe API.",
        evidence_ids=[evidence.evidence_id],
    )
    return AgentReport(
        run_id="run-report",
        status=RunStatus.COMPLETED,
        executive_summary="One finding.",
        findings=[finding],
        evidence=[evidence],
    )


def test_markdown_and_sarif_preserve_findings_and_evidence() -> None:
    markdown = render_markdown(report())
    assert "RULE-1" in markdown
    assert "evidence-1" in markdown
    sarif = render_sarif(report())
    assert sarif["version"] == "2.1.0"
    assert sarif["runs"][0]["results"][0]["ruleId"] == "RULE-1"
