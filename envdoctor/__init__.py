"""EnvDoctor — diagnose development environments in seconds."""
__version__ = "1.0.0"
__author__ = "Marcelo Sampaio Rego"
from .models import CheckResult, Severity, Status
__all__ = ["__version__", "CheckResult", "Severity", "Status"]
