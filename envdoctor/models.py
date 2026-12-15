from __future__ import annotations
import enum
from dataclasses import dataclass, field, asdict

class Severity(enum.Enum):
    INFO = "info"; WARNING = "warning"; CRITICAL = "critical"
    @property
    def rank(self): return {"info":0,"warning":1,"critical":2}[self.value]

class Status(enum.Enum):
    PASS = "pass"; WARN = "warn"; FAIL = "fail"; SKIP = "skip"

@dataclass
class CheckResult:
    check_id: str
    category: str
    title: str
    status: Status
    severity: Severity
    detail: str
    fix: str = ""
    evidence: str = ""
    def to_dict(self):
        d = asdict(self); d["status"]=self.status.value; d["severity"]=self.severity.value; return d

@dataclass
class Report:
    target: str
    results: list = field(default_factory=list)
    @property
    def failures(self): return [r for r in self.results if r.status==Status.FAIL]
    @property
    def warnings(self): return [r for r in self.results if r.status==Status.WARN]
    @property
    def passes(self): return [r for r in self.results if r.status==Status.PASS]
    @property
    def score(self):
        if not self.results: return 100
        total=len([r for r in self.results if r.status!=Status.SKIP])
        if total==0: return 100
        pts=sum({Status.PASS:1.0,Status.WARN:0.5,Status.FAIL:0.0,Status.SKIP:0.0}[r.status] for r in self.results if r.status!=Status.SKIP)
        return round(100*pts/total)
    @property
    def exit_code(self):
        if any(r.status==Status.FAIL and r.severity==Severity.CRITICAL for r in self.results): return 2
        if self.failures or self.warnings: return 1
        return 0
    def to_dict(self):
        return {"tool":"envdoctor","version":"1.0.0","target":self.target,"score":self.score,
                "summary":{"pass":len(self.passes),"warn":len(self.warnings),"fail":len(self.failures),"total":len(self.results)},
                "results":[r.to_dict() for r in self.results]}
