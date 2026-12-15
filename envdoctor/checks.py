from __future__ import annotations
import os, platform, shutil, socket, subprocess, sys
from pathlib import Path
from .models import CheckResult, Severity, Status
from .envparse import parse_env_file, compare_env, looks_like_secret

TOOLS = [
    ("python3","Python","--version",(3,9)), ("pip3","pip","--version",None),
    ("git","Git","--version",(2,30)), ("node","Node.js","--version",(18,0)),
    ("npm","npm","--version",None), ("docker","Docker","--version",None),
    ("code","VS Code","--version",None),
]
def _ver_tuple(text):
    import re
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", text or "")
    return tuple(int(x) for x in m.groups(default="0")) if m else None

def check_system():
    out=[]
    out.append(CheckResult("SYS-01","system","Operating system",Status.PASS,Severity.INFO,
        f"{platform.system()} {platform.release()} ({platform.machine()})", evidence=platform.platform()))
    out.append(CheckResult("SYS-02","system","Python interpreter",
        Status.PASS if sys.version_info>=(3,9) else Status.FAIL,
        Severity.WARNING if sys.version_info>=(3,9) else Severity.CRITICAL,
        f"Python {platform.python_version()} at {sys.executable}",
        fix="Install Python 3.9 or newer." if sys.version_info<(3,9) else ""))
    try:
        total = os.sysconf("SC_PAGE_SIZE")*os.sysconf("SC_PHYS_PAGES")/1e9
        detail=f"{total:.1f} GB total RAM (approx.)"; st=Status.PASS if total>=4 else Status.WARN
    except Exception: detail="RAM size unavailable on this platform"; st=Status.SKIP
    out.append(CheckResult("SYS-03","system","Memory",st,Severity.WARNING,detail,
        fix="Consider 8 GB+ RAM for container/AI workloads." if st==Status.WARN else ""))
    return out

def check_disk(path="."):
    usage = shutil.disk_usage(path); free_gb = usage.free/1e9
    st = Status.PASS if free_gb>=10 else (Status.WARN if free_gb>=2 else Status.FAIL)
    return [CheckResult("SYS-04","system","Free disk space",st,
        Severity.WARNING if st!=Status.FAIL else Severity.CRITICAL,
        f"{free_gb:.1f} GB free of {usage.total/1e9:.1f} GB on {Path(path).resolve()}",
        fix="Free disk space; builds and containers need headroom." if st!=Status.PASS else "")]

def check_tools(only_required=False):
    out=[]
    for cmd, name, flag, minimum in TOOLS:
        path = shutil.which(cmd)
        if not path:
            required = cmd in ("python3","git")
            out.append(CheckResult(f"TOOL-{cmd}","tools",f"{name} installed",
                Status.FAIL if required else Status.WARN,
                Severity.CRITICAL if required else Severity.WARNING,
                f"{name} not found on PATH", fix=f"Install {name} and re-run envdoctor."))
            continue
        try:
            proc = subprocess.run([cmd,flag],capture_output=True,text=True,timeout=10)
            ver_text = (proc.stdout or proc.stderr).strip().splitlines()[0] if (proc.stdout or proc.stderr) else ""
        except Exception as e: ver_text=f"version probe failed: {e}"
        ver = _ver_tuple(ver_text)
        st, fix = Status.PASS, ""
        if minimum and ver and ver[:len(minimum)] < minimum:
            st, fix = Status.WARN, f"Upgrade {name} to {'.'.join(map(str,minimum))}+."
        out.append(CheckResult(f"TOOL-{cmd}","tools",f"{name} installed",st,Severity.WARNING,
            f"{ver_text} at {path}", fix=fix, evidence=ver_text))
    return out

def check_ports(ports):
    out=[]
    for p in ports:
        if not isinstance(p,int) or not (1<=p<=65535):
            out.append(CheckResult(f"PORT-{p}","ports",f"Port {p} valid",Status.FAIL,Severity.WARNING,f"Invalid port value: {p!r}",fix="Use a port between 1 and 65535.")); continue
        s=socket.socket()
        try:
            s.bind(("127.0.0.1",p)); free=True
        except OSError: free=False
        finally: s.close()
        out.append(CheckResult(f"PORT-{p}","ports",f"Port {p} available",
            Status.PASS if free else Status.WARN, Severity.WARNING,
            f"Port {p} is free" if free else f"Port {p} is already in use",
            fix="Stop the process using it or pick another port." if not free else ""))
    return out

def check_env_files(directory="."):
    d=Path(directory); out=[]; env_p, ex_p = d/".env", d/".env.example"
    if not ex_p.exists() and not env_p.exists():
        out.append(CheckResult("ENV-00","env","Environment files",Status.SKIP,Severity.INFO,"No .env or .env.example in this directory")); return out
    if env_p.exists() and not ex_p.exists():
        out.append(CheckResult("ENV-01","env",".env.example present",Status.WARN,Severity.WARNING,".env exists but there is no .env.example to document required variables",fix="Add a .env.example with keys only (no real values)."))
    if ex_p.exists() and not env_p.exists():
        out.append(CheckResult("ENV-02","env",".env present",Status.WARN,Severity.WARNING,".env.example exists but .env is missing",fix="Copy .env.example to .env and fill in your values."))
    if env_p.exists():
        env, errors = parse_env_file(env_p)
        for e in errors:
            out.append(CheckResult("ENV-PARSE","env",".env syntax",Status.FAIL,Severity.WARNING,f".env {e}",fix="Fix the line so it reads KEY=value."))
        if not errors:
            out.append(CheckResult("ENV-PARSE","env",".env syntax",Status.PASS,Severity.INFO,f".env parses cleanly ({len(env)} variables)"))
        for k,v in env.items():
            label = looks_like_secret(k,v)
            if label:
                out.append(CheckResult(f"ENV-SECRET-{k}","env",f"No leaked secret in {k}",Status.WARN,Severity.CRITICAL,
                    f"{k} looks like a real {label}. Value is never printed by EnvDoctor.",
                    fix="Make sure .env is git-ignored; rotate the credential if it was ever committed."))
        if ex_p.exists():
            example,_ = parse_env_file(ex_p)
            diff = compare_env(env, example)
            for k in diff["missing"]:
                out.append(CheckResult(f"ENV-MISS-{k}","env",f"Variable {k} defined",Status.FAIL,Severity.CRITICAL,f"{k} is in .env.example but missing from .env",fix=f"Add {k} to .env."))
            for k in diff["empty"]:
                out.append(CheckResult(f"ENV-EMPTY-{k}","env",f"Variable {k} has a value",Status.WARN,Severity.WARNING,f"{k} is defined but empty",fix=f"Set a real value for {k}."))
            for k in diff["placeholders"]:
                out.append(CheckResult(f"ENV-PLACE-{k}","env",f"Variable {k} is not a placeholder",Status.WARN,Severity.WARNING,f"{k} still has a placeholder value",fix=f"Replace the placeholder for {k}."))
            if not diff["missing"] and not diff["empty"]:
                out.append(CheckResult("ENV-DRIFT","env",".env matches .env.example",Status.PASS,Severity.INFO,"No missing or empty variables"))
            if diff["extra"]:
                out.append(CheckResult("ENV-EXTRA","env","No undocumented variables",Status.WARN,Severity.INFO,f"Defined in .env but not documented in .env.example: {', '.join(diff['extra'])}",fix="Document extra variables in .env.example (keys only)."))
    return out

def check_git(directory="."):
    d=Path(directory); out=[]
    if not (d/".git").exists():
        out.append(CheckResult("GIT-01","git","Git repository",Status.WARN,Severity.WARNING,"This directory is not a Git repository",fix="Run git init if this project should be versioned.")); return out
    out.append(CheckResult("GIT-01","git","Git repository",Status.PASS,Severity.INFO,"Git repository detected"))
    gi = d/".gitignore"
    if (d/".env").exists():
        covered = gi.exists() and any(l.strip() in (".env",".env*","*.env") for l in gi.read_text(errors="replace").splitlines())
        out.append(CheckResult("GIT-02","git",".env is git-ignored",
            Status.PASS if covered else Status.FAIL,
            Severity.INFO if covered else Severity.CRITICAL,
            ".env is covered by .gitignore" if covered else ".env exists but .gitignore does not cover it — a secret leak waiting to happen",
            fix="Add '.env' to .gitignore." if not covered else ""))
    try:
        proc=subprocess.run(["git","-C",str(d),"status","--porcelain"],capture_output=True,text=True,timeout=10)
        dirty=len([l for l in proc.stdout.splitlines() if l.strip()])
        out.append(CheckResult("GIT-03","git","Working tree state",
            Status.PASS if dirty==0 else Status.WARN, Severity.INFO,
            "Working tree is clean" if dirty==0 else f"{dirty} uncommitted change(s)"))
    except Exception as e:
        out.append(CheckResult("GIT-03","git","Working tree state",Status.SKIP,Severity.INFO,f"git status unavailable: {e}"))
    return out

PROJECT_MARKERS = [("pyproject.toml","Python (pyproject)"),("requirements.txt","Python (requirements)"),("package.json","Node.js"),("Cargo.toml","Rust"),("go.mod","Go"),("pom.xml","Java/Maven"),("build.gradle","Java/Gradle"),("composer.json","PHP"),("Gemfile","Ruby")]
def check_project(directory="."):
    d=Path(directory); out=[]
    found=[label for name,label in PROJECT_MARKERS if (d/name).exists()]
    out.append(CheckResult("PROJ-01","project","Project type detected",
        Status.PASS if found else Status.WARN, Severity.INFO,
        "Detected: "+", ".join(found) if found else "No known project marker file found"))
    for fname, label, sev in [("README.md","README.md",Severity.WARNING),("LICENSE","LICENSE",Severity.INFO),(".gitignore",".gitignore",Severity.WARNING)]:
        exists=(d/fname).exists()
        out.append(CheckResult(f"PROJ-{fname}","project",f"{label} present",
            Status.PASS if exists else Status.WARN, sev,
            f"{fname} found" if exists else f"{fname} is missing",
            fix=f"Add a {fname}." if not exists else ""))
    tests_dir = (d/"tests").exists() or (d/"test").exists()
    out.append(CheckResult("PROJ-TESTS","project","Tests directory",
        Status.PASS if tests_dir else Status.WARN, Severity.WARNING,
        "tests/ directory found" if tests_dir else "No tests/ directory — untested code breaks silently",
        fix="Add automated tests." if not tests_dir else ""))
    return out

def run_all(directory=".", ports=(3000,5000,8000,5432)):
    results=[]; results+=check_system(); results+=check_disk(directory)
    results+=check_tools(); results+=check_ports(list(ports))
    results+=check_env_files(directory); results+=check_git(directory); results+=check_project(directory)
    from .models import Report
    return Report(target=str(Path(directory).resolve()), results=results)
