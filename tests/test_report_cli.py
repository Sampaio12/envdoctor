from envdoctor.models import Report, CheckResult, Severity, Status
from envdoctor.report import render_text, render_json, render_html
from envdoctor.cli import main, build_demo
import json
def _report():
    return Report(target="/tmp/x", results=[
        CheckResult("A","system","OS",Status.PASS,Severity.INFO,"Linux"),
        CheckResult("B","env","Key",Status.FAIL,Severity.CRITICAL,"missing",fix="Add it")])
def test_score_and_exit_code():
    r=_report(); assert r.score==50 and r.exit_code==2
def test_empty_report_score_100():
    assert Report(target="x").score==100 and Report(target="x").exit_code==0
def test_render_json_valid():
    d=json.loads(render_json(_report())); assert d["summary"]["fail"]==1
def test_render_text_contains_fix():
    assert "Add it" in render_text(_report())
def test_render_html_escapes():
    r=Report(target="<script>", results=[]); assert "<script>" not in render_html(r)
def test_cli_ports_free(capsys):
    assert main(["ports","59999"]) in (0,1)
def test_cli_env_no_files(tmp_path, capsys):
    assert main(["env",str(tmp_path)])==0
def test_demo_creates_broken_project(tmp_path):
    d=build_demo(tmp_path/"demo"); assert (d/".env").exists()
    assert main(["demo","--dir",str(tmp_path/"demo2")])==2  # missing API_KEY is a critical failure
def test_cli_scan_self(capsys):
    assert main(["scan",".","--ports","59998"]) in (0,1,2)
def test_repeated_scan_idempotent(capsys):
    a=main(["scan",".","--ports","59997"]); b=main(["scan",".","--ports","59997"]); assert a==b
