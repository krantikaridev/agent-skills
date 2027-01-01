"""Policy for the read-only metrics MCP server: who may read what, the data, and the audit log.

Standard library only, so it can be tested without the MCP SDK. A port swaps
`load_report`, the access list and the fixed tables below; the protocol code in
`metrics_server.py` does not change.

Nothing here writes to the data source. The only file written is the audit log.
"""

from __future__ import annotations

import json
import math
import os
import re
import time
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent

# Fixed text and units. They are never read from the report, so a poisoned report
# cannot put words in front of the model through them.
EXPLANATIONS = {
    "issues_closed": "Number of issues closed in the period. A count; says nothing about their content.",
    "pr_time_to_merge_hours": "Median hours from a pull request opening to it merging, over pull requests merged in the period.",
    "review_pass_rate": "Percent of reviews in the period that ended in a pass at the reviewed commit.",
}
UNITS = {
    "issues_closed": "count",
    "pr_time_to_merge_hours": "hours (median)",
    "review_pass_rate": "percent",
}
PERIOD_RE = re.compile(r"\d{1,3}[dwmy]")
ARG_MAX = 64  # longest argument kept in the audit log


class Refused(Exception):
    """A call that returns no data. `reason` is a fixed code; `detail` never echoes input."""

    def __init__(self, reason: str, detail: str = "", hint: str = ""):
        super().__init__(reason)
        self.reason, self.detail, self.hint = reason, detail, hint


class Policy:
    def __init__(self, report_path: Path, access_path: Path, audit_path: Path):
        self.report_path = Path(report_path)
        self.access_path = Path(access_path)
        self.audit_path = Path(audit_path)

    @classmethod
    def from_env(cls, env: Mapping[str, str] = os.environ) -> Policy:
        return cls(
            Path(env.get("METRICS_MCP_REPORT", HERE / "synthetic_report.json")),
            Path(env.get("METRICS_MCP_ACCESS", HERE / "access.json")),
            Path(env.get("METRICS_MCP_AUDIT", Path.home() / ".cache" / "metrics-mcp" / "audit.jsonl")),
        )

    # --- data sources (swap these when porting) ---

    def load_report(self) -> dict[str, Any]:
        try:
            report = json.loads(self.report_path.read_text())
        except (OSError, ValueError):
            raise Refused("report_unavailable", "the report could not be read")
        if not isinstance(report, dict) or not isinstance(report.get("metrics"), dict):
            raise Refused("bad_report", "the report has no metrics table")
        return report

    def load_access(self) -> dict[str, list[str]]:
        try:
            users = json.loads(self.access_path.read_text()).get("users", {})
        except (OSError, ValueError, AttributeError):
            raise Refused("access_unavailable", "the access list could not be read")
        if not isinstance(users, dict):
            raise Refused("access_unavailable", "the access list has no users table")
        return users

    # --- the access check ---

    def allowed_metrics(self, user: str | None) -> list[str]:
        if not user:
            raise Refused("not_signed_in", "no user for this call", "sign in first")
        entry = self.load_access().get(user)
        if not isinstance(entry, list):
            raise Refused("no_access", "this user has no access", "ask the owner to add you")
        return [m for m in entry if isinstance(m, str) and m in UNITS]

    def check_metric(self, allowed: list[str], metric: Any) -> str:
        if not isinstance(metric, str) or metric not in allowed:
            raise Refused("metric_not_allowed", "unknown metric or not permitted for you", "call list_metrics")
        return metric

    # --- the data is data, never instructions ---

    @staticmethod
    def safe_periods(report: dict[str, Any]) -> list[str]:
        periods = report.get("periods")
        if not isinstance(periods, list) or not all(isinstance(p, str) and PERIOD_RE.fullmatch(p) for p in periods):
            raise Refused("bad_report", "the report's periods are not valid")
        return periods

    @staticmethod
    def check_period(periods: list[str], period: Any) -> str:
        if not isinstance(period, str) or period not in periods:
            raise Refused("bad_period", "period must be one of " + ", ".join(periods), "call list_metrics")
        return period

    @staticmethod
    def safe_value(report: dict[str, Any], metric: str, period: str) -> int | float:
        try:
            value = report["metrics"][metric]["values"][period]
        except (KeyError, TypeError):
            raise Refused("bad_report", "the report has no value for that metric and period")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise Refused("bad_report", "the report value is not a number")
        return value

    # --- the audit log ---

    def audit(self, user: str | None, tool: str, args: Any, decision: str, reason: str = "") -> None:
        """Append one line. Raise Refused if it cannot be written, so no data leaves unlogged."""
        entry = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "who": user or "(anonymous)",
            "tool": str(tool)[:ARG_MAX],
            "args": {str(k)[:ARG_MAX]: str(v)[:ARG_MAX] for k, v in args.items()} if isinstance(args, dict) else {},
            "decision": decision,
            "reason": reason,
        }
        try:
            self.audit_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            fd = os.open(self.audit_path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
            with os.fdopen(fd, "a") as fh:
                fh.write(json.dumps(entry, sort_keys=True) + "\n")
        except OSError:
            raise Refused("audit_unavailable", "could not write the audit log", "fix the audit path")


TOOL_NAMES = ("list_metrics", "get_metric", "explain_metric")


def answer(policy: Policy, user: str | None, tool: str, args: Any) -> dict[str, Any]:
    """Run one tool call end to end: every check, then one audit line, then the data.

    Returns the payload. A refusal returns `{"ok": False, ...}`. Each call writes exactly
    one audit line with its final decision; if that line cannot be written, no data
    is returned.
    """
    try:
        try:
            payload = _compute(policy, user, tool, args)
        except Refused:
            raise
        except Exception:  # noqa: BLE001 - every failure must still be audited
            # A bug or an odd input must still leave an audit line, and never data or a trace.
            raise Refused("internal_error", "the server could not answer this call") from None
    except Refused as exc:
        refusal = {"ok": False, "reason": exc.reason, "detail": exc.detail, "hint": exc.hint}
        try:
            policy.audit(user, tool, args, "refused", exc.reason)
        except Refused as audit_exc:
            refusal = {"ok": False, "reason": audit_exc.reason, "detail": audit_exc.detail, "hint": audit_exc.hint}
        return refusal
    try:
        policy.audit(user, tool, args, "allowed")
    except Refused as exc:
        return {"ok": False, "reason": exc.reason, "detail": exc.detail, "hint": exc.hint}
    return payload


def _compute(policy: Policy, user: str | None, tool: str, args: Any) -> dict[str, Any]:
    if tool not in TOOL_NAMES:
        raise Refused("unknown_tool", "this server has no such tool", "call tools/list")
    if not isinstance(args, dict):
        raise Refused("bad_request", "arguments must be an object")
    allowed = policy.allowed_metrics(user)  # the one access check for this call
    report = policy.load_report()
    periods = policy.safe_periods(report)
    if tool == "list_metrics":
        return {
            "ok": True,
            "metrics": [{"metric": m, "unit": UNITS[m]} for m in allowed if m in report["metrics"]],
            "periods": periods,
            "synthetic": report.get("synthetic") is True,
        }
    metric = policy.check_metric(allowed, args.get("metric"))
    if metric not in report["metrics"]:
        raise Refused("metric_not_allowed", "unknown metric or not permitted for you", "call list_metrics")
    if tool == "explain_metric":
        return {"ok": True, "metric": metric, "explanation": EXPLANATIONS[metric]}
    period = policy.check_period(periods, args.get("period"))
    return {
        "ok": True,
        "metric": metric,
        "period": period,
        "unit": UNITS[metric],
        "value": policy.safe_value(report, metric, period),
        "synthetic": report.get("synthetic") is True,
    }


UserResolver = Callable[[], "str | None"]


def env_user(env: Mapping[str, str] = os.environ) -> UserResolver:
    """For stdio only: the host that signed the person in starts the server with their id."""
    fixed = env.get("METRICS_MCP_USER", "").strip() or None
    return lambda: fixed


def token_user(get_token: Callable[[], Any]) -> UserResolver:
    """For HTTP: the user is the subject of the verified bearer token on this request, or nobody.

    Never fall back to the token's client_id: that names the app that asked, not the
    person, so every user of one app would share one access entry.
    """

    def resolve() -> str | None:
        token = get_token()
        subject = getattr(token, "subject", None) if token is not None else None
        return subject.strip() or None if isinstance(subject, str) else None

    return resolve
