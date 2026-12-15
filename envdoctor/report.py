from __future__ import annotations
import html, json
ICON={ "pass":"✅ PASS","warn":"⚠️  WARN","fail":"❌ FAIL","skip":"⏭️  SKIP"}
def render_text(report):
    lines=[f"EnvDoctor report — {report.target}", f"Health score: {report.score}/100  "
           f"(pass={len(report.passes)} warn={len(report.warnings)} fail={len(report.failures)})","-"*72]
    cat=None
    for r in report.results:
        if r.category!=cat: cat=r.category; lines.append(f"\n[{cat.upper()}]")
        lines.append(f"{ICON[r.status.value]} {r.title} — {r.detail}")
        if r.fix and r.status.value in ("warn","fail"): lines.append(f"       fix: {r.fix}")
    lines.append("\n"+"-"*72)
    lines.append("Note: EnvDoctor never prints secret values.")
    return "\n".join(lines)
def render_json(report): return json.dumps(report.to_dict(), indent=2, ensure_ascii=False)
def render_html(report):
    rows="".join(f"<tr><td>{html.escape(r.category)}</td><td>{ICON[r.status.value]}</td><td>{html.escape(r.title)}</td><td>{html.escape(r.detail)}</td><td>{html.escape(r.fix)}</td></tr>" for r in report.results)
    return ("<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
      f"<title>EnvDoctor — {html.escape(report.target)}</title>"
      "<style>body{font-family:system-ui,sans-serif;margin:2rem}table{border-collapse:collapse;width:100%}td,th{border:1px solid #ccc;padding:.4rem}th{background:#111;color:#fff}</style></head><body>"
      f"<h1>🩺 EnvDoctor</h1><p>Target: {html.escape(report.target)}</p><h2>Health score: {report.score}/100</h2>"
      f"<table><tr><th>Category</th><th>Status</th><th>Check</th><th>Detail</th><th>Fix</th></tr>{rows}</table>"
      "<p>Secret values are never printed.</p></body></html>")
