---
name: read-only-mcp-server
description: "Build or port a small read-only MCP server that lets a person ask their own AI assistant about an aggregate report, with a server-side access check per user, an audit log and tests, on the official MCP Python SDK. Use when asked for an MCP connector, MCP server or MCP tools over data you already have, when a connector must not write, or when reviewing one for access, audit or prompt-injection gaps."
---

# Read-only MCP server

Goal: an assistant can read a few aggregate numbers for the signed-in person, and nothing else: no write tool, no data for a person without access, no report text that can instruct the model, and one audit line for every call.

The worked example in `skills/read-only-mcp-server/scripts/` has three tools over a synthetic report: `list_metrics`, `get_metric(metric, period)`, `explain_metric(metric)`.

## Steps

1. Adopt first: use the official MCP SDK (pinned in `skills/read-only-mcp-server/requirements.txt`) and the low-level `Server`, so one `on_call_tool` handler sees every call, unknown tools included.
2. Keep the policy in its own standard-library module (`metrics_policy.py`): access, data checks and audit, testable without the SDK. The server file only declares tools and calls `answer()`.
3. Mark every tool `read_only_hint=True`, `destructive_hint=False`. A test asserts the exact tool list, so adding a tool is a reviewed decision, not an edit.
4. Resolve the user per call on the server. Over stdio, the host that signed the person in sets `METRICS_MCP_USER` (`env_user`). Over HTTP, pass `token_user(get_access_token)` from `mcp.server.auth.middleware.auth_context`, so the user is the subject of the verified token; never fall back to the token's client id (that names the app, not the person), and never read a user from tool arguments or from the env var on HTTP.
5. In `answer()`: run every check (tool known, user signed in and on the access list, metric allowed and present, period valid, value a finite number), then write one audit line with the final decision, then return data. If the audit line cannot be written, return `audit_unavailable` and no data. An unexpected error becomes `internal_error` with its own audit line, never a trace.
6. Take units and explanations from fixed tables in code. Accept periods only if they match a short pattern. Refuse a non-number value as `bad_report`. Never echo report text or arguments in a refusal.
7. Replace the synthetic report and access list with the real aggregate source and the sign-in provider's groups. Aggregates only: if a number could identify a person, do not expose it.

## Try it locally

```bash
pip install -r skills/read-only-mcp-server/requirements.txt
python3 -m unittest tests/test_read_only_mcp_server.py -v
METRICS_MCP_USER=demo-lead python3 skills/read-only-mcp-server/scripts/metrics_server.py
```

To an MCP host, register the last line as a stdio server. `demo-viewer` sees only `issues_closed`, which shows the access check. The audit log is `~/.cache/metrics-mcp/audit.jsonl` (override with `METRICS_MCP_AUDIT`), created mode 0600 in a 0700 folder.

Worked correctly when: `tests/test_read_only_mcp_server.py` passes with the SDK installed (no tests skipped), the stdio test reads `118` as `demo-viewer`, and a mutant that reads a value, unit or period straight from the report, skips the access check or ignores an audit failure turns a test red.

## Pitfalls this came from

- An earlier version took the unit, the periods and the value from the report. A poisoned report could then send free text to the model in those fields, though the explanation was fixed. Check every field that reaches the model, not only the obvious one.
- Auditing "allowed" before the period check wrote two lines for one refused call, and an unknown tool wrote none. Check everything first, then write exactly one line.
- Two access checks per call (one before the audit, one in the handler) invite a port to drop one thinking the other covers it. Keep one, and pass its result on.
- The audit log holds user names; the default umask left it readable by others.
- An SDK major version can rename the high-level class; the low-level `Server(on_list_tools=..., on_call_tool=...)` and `mcp_types` kept the port small. Pin the version and run the stdio test after any bump.

## Not covered here

Hosting, a sign-in provider, tunnels, and linking a person's assistant account are separate decisions with cost and exposure; the person decides them. A hosted version needs `Server.streamable_http_app()` behind the SDK's bearer-token auth, with `token_user` as the resolver, and the same tests plus a test that a request without a token gets `not_signed_in`.
