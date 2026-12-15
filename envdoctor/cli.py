from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from .checks import run_all, check_env_files, check_ports, check_tools
from .models import Report
from .report import render_text, render_json, render_html

def _emit(report, fmt, out):
    text = {"text":render_text,"json":render_json,"html":render_html}[fmt](report)
    if out: Path(out).write_text(text, encoding="utf-8"); print(f"Report written to {out}")
    else: print(text)
    return report.exit_code

def build_demo(base):
    d=Path(base); d.mkdir(parents=True, exist_ok=True)
    (d/".env.example").write_text("DATABASE_URL=\nAPI_KEY=\nDEBUG=\n")
    (d/".env").write_text("DATABASE_URL=postgres://localhost/demo\nDEBUG=changeme\n")
    (d/"README.md").write_text("# Demo project\n")
    (d/"requirements.txt").write_text("")
    return d

def main(argv=None):
    p=argparse.ArgumentParser(prog="envdoctor", description="Diagnose development environments in seconds.")
    sub=p.add_subparsers(dest="cmd", required=True)
    s=sub.add_parser("scan", help="Full diagnosis of a directory")
    s.add_argument("path", nargs="?", default="."); s.add_argument("--ports", default="3000,5000,8000,5432")
    s.add_argument("--format", choices=["text","json","html"], default="text"); s.add_argument("--out")
    e=sub.add_parser("env", help="Check .env against .env.example"); e.add_argument("path", nargs="?", default=".")
    e.add_argument("--format", choices=["text","json","html"], default="text"); e.add_argument("--out")
    po=sub.add_parser("ports", help="Check whether ports are free"); po.add_argument("ports", nargs="+", type=int)
    po.add_argument("--format", choices=["text","json","html"], default="text"); po.add_argument("--out")
    t=sub.add_parser("tools", help="Check installed developer tools")
    t.add_argument("--format", choices=["text","json","html"], default="text"); t.add_argument("--out")
    dm=sub.add_parser("demo", help="Create a broken demo project and diagnose it"); dm.add_argument("--dir", default="/tmp/envdoctor-demo")
    args=p.parse_args(argv)
    if args.cmd=="scan":
        try: ports=tuple(int(x) for x in args.ports.split(",") if x.strip())
        except ValueError: print("error: --ports must be comma-separated numbers", file=sys.stderr); return 2
        return _emit(run_all(args.path, ports), args.format, args.out)
    if args.cmd=="env": return _emit(Report(target=str(Path(args.path).resolve()), results=check_env_files(args.path)), args.format, args.out)
    if args.cmd=="ports": return _emit(Report(target="localhost", results=check_ports(args.ports)), args.format, args.out)
    if args.cmd=="tools": return _emit(Report(target="localhost", results=check_tools()), args.format, args.out)
    if args.cmd=="demo":
        d=build_demo(args.dir); print(f"Demo project created at {d} (intentionally broken)\n")
        return _emit(run_all(str(d)), "text", None)
    return 2
if __name__=="__main__": raise SystemExit(main())
