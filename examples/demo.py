"""Run: python examples/demo.py — builds a broken demo project and diagnoses it."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from envdoctor.cli import build_demo
from envdoctor.checks import run_all
from envdoctor.report import render_text
if __name__ == "__main__":
    d = build_demo("/tmp/envdoctor-demo")
    print(render_text(run_all(str(d))))
