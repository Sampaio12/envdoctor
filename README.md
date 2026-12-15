# 🩺 EnvDoctor

**Diagnose your development environment in seconds — before a broken setup costs you hours.**

![EnvDoctor demo output](docs/demo-output.png)

*Real output of `envdoctor demo` (a deliberately broken project) — no mockups.*

[![Version](https://img.shields.io/badge/version-1.0.0-blue)]() [![Tests](https://img.shields.io/badge/tests-31%20passed-brightgreen)]() [![License: MIT](https://img.shields.io/badge/license-MIT-green)]() [![Dependencies](https://img.shields.io/badge/runtime%20dependencies-zero-brightgreen)]()

## The problem

Every developer has lost hours to a setup that *almost* works: a missing variable in `.env`, a placeholder password never replaced, a port already taken, an outdated Git, a real API key sitting in a file that is **not** git-ignored. These failures surface late — in production, in a demo, in a leaked repository.

**EnvDoctor finds them in seconds, locally, and tells you exactly how to fix each one.** It never prints secret values, never sends anything over the network, and has **zero runtime dependencies**.

## Who is it for?

- Developers starting a project on a new machine
- Teams onboarding new members ("works on my machine" — now you can prove why not)
- Freelancers auditing a client project before touching it
- CI pipelines that should fail fast on a broken environment

## Install

```bash
git clone https://github.com/Sampaio12/envdoctor.git
cd envdoctor
pip install .
envdoctor scan .
```

No virtualenv ceremony, no extra dependencies — Python 3.9+ standard library only.

## Usage

```bash
envdoctor scan .                          # full diagnosis (system, tools, ports, .env, Git, project)
envdoctor scan . --ports 3000,8080        # custom ports
envdoctor scan . --format json --out report.json
envdoctor scan . --format html --out report.html
envdoctor env .                           # only the .env checks
envdoctor ports 3000 5432 8000            # only port availability
envdoctor tools                           # only tool/version checks
envdoctor demo                            # build a broken demo project and diagnose it
```

### Real output (excerpt)

```
EnvDoctor report — /home/user/my-project
Health score: 77/100  (pass=15 warn=7 fail=2)
------------------------------------------------------------------------
[ENV]
✅ PASS .env syntax — .env parses cleanly (2 variables)
❌ FAIL Variable API_KEY defined — API_KEY is in .env.example but missing from .env
       fix: Add API_KEY to .env.
⚠️  WARN Variable DEBUG is not a placeholder — DEBUG still has a placeholder value
       fix: Replace the placeholder for DEBUG.
```

**Exit codes (CI-friendly):** `0` healthy · `1` warnings/failures · `2` a critical failure exists.

## What it checks

| Category | Checks |
|---|---|
| System | OS, Python ≥ 3.9, RAM, free disk space |
| Tools | Python, pip, Git (≥ 2.30), Node.js (≥ 18), npm, Docker, VS Code — presence + versions |
| Ports | Are the ports your app needs actually free? (invalid ports are rejected, not crashed on) |
| .env | Syntax, drift vs `.env.example` (missing / empty / extra), placeholders never replaced, **secret-pattern detection** (GitHub/AWS/Slack/OpenAI-style keys, private keys, high-entropy values in sensitive variables) — *values are never printed* |
| Git | Repository present, **`.env` covered by `.gitignore`**, uncommitted changes |
| Project | Type detection (Python/Node/Rust/Go/Java/PHP/Ruby), README, LICENSE, .gitignore, tests directory |

## Security

Defensive and read-only by design: no network calls, ports are bound only momentarily on `127.0.0.1`, and secret values never appear in any report format (text, JSON or HTML) — only the variable name and the pattern type. See [SECURITY.md](SECURITY.md).

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). In short: `cli → checks → Report → renderers`, stdlib only.

## Tests

```bash
pip install -e ".[dev]"
python -m pytest -q     # 31 tests
```

Full test matrix with expected/obtained results: [TESTES.md](TESTES.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) — keep the zero-dependency rule and add a test for every new check.

## License

MIT © Marcelo Sampaio Rego — see [LICENSE](LICENSE).

---

**Em português:** veja [README-pt.md](README-pt.md).
