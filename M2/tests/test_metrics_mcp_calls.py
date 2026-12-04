"""D-060: the door counts MCP calls explicitly (the Learning UI Viewer's Week 5 "MCP call count"), on top of its
total request count. EMF lines are read back from the local metrics file; nothing reaches AWS."""
import json

from claimsense import metrics


def lines(path):
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def test_a_request_to_mcp_is_counted_as_an_mcp_call(tmp_path, monkeypatch):
    f = tmp_path / "metrics.jsonl"
    monkeypatch.setenv("CLAIMSENSE_METRICS_FILE", str(f))
    monkeypatch.setenv("CLAIMSENSE_METRICS", "0")
    metrics.request("door", 200, 0, "/mcp")
    metrics.request("door", 200, 0, "/claims/CLM-2024-1800")
    mcp, rest = lines(f)
    assert mcp["McpCalls"] == 1 and mcp["Requests"] == 1
    assert "McpCalls" not in rest and rest["Requests"] == 1
    names = [m["Name"] for m in mcp["_aws"]["CloudWatchMetrics"][0]["Metrics"]]
    assert "McpCalls" in names
