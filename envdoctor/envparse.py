from __future__ import annotations
import re
from pathlib import Path

SECRET_PATTERNS = [
    (re.compile(r"^ghp_[A-Za-z0-9]{20,}$"), "GitHub personal access token"),
    (re.compile(r"^github_pat_[A-Za-z0-9_]{20,}$"), "GitHub fine-grained token"),
    (re.compile(r"^sk-[A-Za-z0-9]{20,}$"), "API secret key (sk-...)"),
    (re.compile(r"^AKIA[0-9A-Z]{16}$"), "AWS access key ID"),
    (re.compile(r"^xox[baprs]-[A-Za-z0-9-]{10,}$"), "Slack token"),
    (re.compile(r"^-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"), "private key"),
    (re.compile(r"^AIza[A-Za-z0-9_-]{30,}$"), "Google API key"),
]
PLACEHOLDERS = {"", "changeme", "change-me", "your-key-here", "xxx", "todo", "example", "placeholder", "secret", "password"}
SENSITIVE_NAMES = ("SECRET","PASSWORD","PASSWD","TOKEN","API_KEY","APIKEY","PRIVATE","CREDENTIAL","AUTH")

def parse_env_file(path):
    """Parse a .env file. Returns dict key->value (values never logged by callers)."""
    entries = {}
    errors = []
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    for i, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"): continue
        if line.startswith("export "): line = line[7:].strip()
        if "=" not in line:
            errors.append(f"line {i}: no '=' found"); continue
        key, _, value = line.partition("=")
        key = key.strip()
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
            errors.append(f"line {i}: invalid variable name {key!r}"); continue
        value = value.strip()
        if len(value)>=2 and value[0]==value[-1] and value[0] in "\"'": value = value[1:-1]
        entries[key] = value
    return entries, errors

def looks_like_secret(key, value):
    if not value: return None
    for pat, label in SECRET_PATTERNS:
        if pat.match(value.strip()): return label
    if any(s in key.upper() for s in SENSITIVE_NAMES) and len(value)>=24:
        import math, collections
        freq = collections.Counter(value); n=len(value)
        entropy = -sum((c/n)*math.log2(c/n) for c in freq.values())
        if entropy>3.5: return "high-entropy value in a sensitive variable"
    return None

def is_placeholder(value): return value.strip().lower() in PLACEHOLDERS

def compare_env(env, example):
    missing = sorted(set(example)-set(env))
    extra = sorted(set(env)-set(example))
    empty = sorted(k for k in env if not env[k].strip())
    placeholders = sorted(k for k in env if is_placeholder(env[k]))
    return {"missing":missing,"extra":extra,"empty":empty,"placeholders":placeholders}
