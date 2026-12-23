"""Check the OpenAI package against its restricted server contract, offline."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / "plugins/instapods-openai"
HOST = "https://app.instapods.com"
RESOURCE = HOST + "/api/mcp/openai"
SCOPE = "mcp:existing_pods"
# Required arguments. Optional filters on reads may vary between server versions.
ORIGINAL = {
    "list_pods": set(),
    "get_pod": {"name"},
    "get_logs": {"name"},
    "get_deployment": {"name"},
    "deploy_pod": {"name", "pod_id", "files"},
    "deploy_from_repo": {"name", "pod_id", "repo"},
}
WRITES = {"deploy_pod", "deploy_from_repo"}
# All four additional reads take the pod name. Only list_files also takes a path.
ROUND_ONE_READS = {
    "list_domains": {"name"},
    "list_backups": {"name"},
    "list_files": {"name", "path"},
    "list_env_names": {"name"},
}
TOOLS = {**ORIGINAL, **{name: {"name"} for name in ROUND_ONE_READS}}
# Explicit response fields for the new reads. A change here needs review even
# when the OAuth scope and the read-only annotation have stayed the same.
LIST_FIELDS = {
    "list_domains": ("domains", {"url"}, {"domain", "status", "ssl_status", "live", "detail", "updated_at"}),
    "list_backups": ("backups", {"total"}, {"status", "trigger", "size_bytes", "created_at", "finished_at", "detail"}),
    "list_files": ("entries", {"path", "truncated"}, {"name", "type", "size_bytes"}),
    "list_env_names": ("names", {"omitted"}, set()),
}


def check(condition, message):
    if not condition:
        raise SystemExit("FAIL " + message)


def tool_map(payload):
    data = payload.get("result", payload)
    check(not data.get("nextCursor"), "supply all pages of tools/list")
    tools = data.get("tools")
    check(isinstance(tools, list) and all(isinstance(t, dict) and t.get("name") for t in tools),
          "supply a tools/list response")
    by_name = {t["name"]: t for t in tools}
    check(len(by_name) == len(tools), "duplicate tool name")
    return by_name


def check_read_output(name, schema):
    field, extra, item_fields = LIST_FIELDS[name]
    props = schema.get("properties", {})
    check(set(props) == {"pod", "pod_id", "count", field} | extra,
          name + " unexpected output fields")
    check(props[field].get("type") == "array", name + " missing list")
    item = props[field].get("items", {})
    if item_fields:
        check(item.get("type") == "object" and set(item.get("properties", {})) == item_fields,
              name + " unexpected list entry fields")
    else:
        check(item.get("type") == "string", name + " must return names only")


def check_server(payload, baseline=None):
    tools = tool_map(payload)
    if baseline is not None:
        original = tool_map(baseline)
        check(original.keys() == ORIGINAL.keys(), "expected the original six-tool baseline")
        for name, tool in original.items():
            check(tools.get(name) == tool, name + " differs from baseline")
    check(tools.keys() == TOOLS.keys(), "unexpected or missing tools on restricted route")
    for name, tool in tools.items():
        check(tool.get("_meta", {}).get("securitySchemes") ==
              [{"type": "oauth2", "scopes": [SCOPE]}], name + " OAuth scope")
        schema = tool.get("inputSchema", {})
        inputs = set(schema.get("properties", {}))
        required = set(schema.get("required", []))
        check(required == TOOLS[name] and required <= inputs, name + " required arguments")
        if name in ROUND_ONE_READS:
            check(inputs == ROUND_ONE_READS[name], name + " unexpected read arguments")
            check(tool.get("description") and tool.get("outputSchema", {}).get("type") == "object",
                  name + " missing description or output schema")
            check_read_output(name, tool["outputSchema"])
        check(not inputs.intersection({"plan", "region", "preset", "branch", "subdirectory"}),
              name + " unexpected provisioning or branch arguments")
        if name in WRITES:
            check(inputs == required, name + " unexpected write arguments")
        hints = tool["annotations"]
        check(hints["readOnlyHint"] is (name not in WRITES), name + " readOnlyHint")
        check(hints["destructiveHint"] is (name in WRITES), name + " destructiveHint")
        check(hints["openWorldHint"] is (name in WRITES), name + " openWorldHint")
        check(hints.get("idempotentHint") is (name != "deploy_from_repo"), name + " idempotentHint")
        check(not re.search(r'"(?:plan|plan_slug|price_monthly_cents|trial_claim_url)"\s*:',
                            json.dumps(tool["outputSchema"])), name + " contains billing fields")
    print(f"PASS {len(tools)} restricted tools, arguments, OAuth scope, annotations and output checks")


def check_package(root):
    manifest = json.loads((root / "plugin.json").read_text())
    servers = json.loads((root / "mcp.json").read_text())["mcpServers"]
    check(manifest["name"] == "instapods" and list(servers) == ["instapods"], "stable identity")
    server = servers["instapods"]
    check(server == {
        "type": "streamable-http",
        "url": RESOURCE,
        "extensions": {"com.openai": {"auth": {
            "type": "oauth", "resource": RESOURCE, "baseScopes": [SCOPE],
            "authorizationUrl": HOST + "/oauth/authorize",
            "tokenUrl": HOST + "/api/oauth/token",
            "registrationUrl": HOST + "/api/oauth/register",
            "client": {"mode": "dcr"},
        }}},
    }, "unexpected resource, OAuth configuration or server fields")
    review = manifest["extensions"]["com.openai"]["review"]
    check(review.get("commerce") is False and review.get("commerce_description"),
          "recheck the billing declaration for the restricted server")
    cases = review["test_cases"]
    check(len(cases["positive"]) == 5 and len(cases["negative"]) == 3, "review case counts")
    covered = set()
    for case in cases["positive"]:
        names = {n.strip() for n in case["tools_triggered"].split(",")}
        check(names <= TOOLS.keys() and len(names & WRITES) <= 1, case["description"])
        if names & WRITES:
            check("get_pod" in names, "write case must verify the pod")
        covered |= names
    check(covered == TOOLS.keys(), "missing positive coverage")
    check(all(not c.get("tools_triggered") for c in cases["negative"]), "unexpected negative call")
    skills = {p.parent.name: p.read_text() for p in (root / "skills").glob("*/SKILL.md")}
    read_skills = {
        "check-my-apps": {"list_pods", "get_pod", "list_domains", "list_backups"},
        "fix-my-site": {"get_pod", "get_logs", "get_deployment", "list_files", "list_env_names"},
    }
    check(set(skills) == set(read_skills) | {"deploy-app", "deploy-from-repo"}, "unexpected skills")
    for name, text in skills.items():
        calls = set(re.findall(r"`([a-z]+_[a-z_]+)`", text)) - {"pod_id", "deployment_id"}
        check(calls <= TOOLS.keys(), name + " references unavailable tools")
        if name in read_skills:
            check(not calls & WRITES, name + " must be read-only")
            check(read_skills[name] <= calls, name + " is missing a required read")
        else:
            expected = "deploy_pod" if name == "deploy-app" else "deploy_from_repo"
            check(calls & WRITES == {expected} and "get_pod" in calls and "`pod_id`" in text,
                  name + " must use the intended write and bind the target")
    print("PASS plugin identity, OAuth configuration, review coverage and skill routing")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tools", type=Path, help="Sanitized tools/list response from the restricted server")
    parser.add_argument("--round-one-baseline", type=Path,
                        help="Check the four extra staged reads against the original six-tool response")
    args = parser.parse_args()
    if args.round_one_baseline and not args.tools:
        parser.error("--round-one-baseline requires --tools")
    check_package(ROOT)
    if args.tools:
        check_server(json.loads(args.tools.read_text()),
                     json.loads(args.round_one_baseline.read_text()) if args.round_one_baseline else None)
    else:
        print("Server checks skipped. Supply --tools to check the serialized definitions.")
