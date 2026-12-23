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
TOOLS = {
    "list_pods": set(),
    "get_pod": {"name"},
    "get_logs": {"name"},
    "get_deployment": {"name"},
    "deploy_pod": {"name", "pod_id", "files"},
    "deploy_from_repo": {"name", "pod_id", "repo"},
}
WRITES = {"deploy_pod", "deploy_from_repo"}


def check(condition, message):
    if not condition:
        raise SystemExit("FAIL " + message)


def check_server(payload):
    data = payload.get("result", payload)
    tools = data["tools"]
    check(len(tools) == len(TOOLS) and {t["name"] for t in tools} == TOOLS.keys(),
          "unexpected or missing tools on restricted route")
    for tool in tools:
        name = tool["name"]
        check(tool.get("_meta", {}).get("securitySchemes") ==
              [{"type": "oauth2", "scopes": [SCOPE]}], name + " OAuth scope")
        schema = tool["inputSchema"]
        inputs = set(schema.get("properties", {}))
        required = set(schema.get("required", []))
        check(required == TOOLS[name] and required <= inputs, name + " required arguments")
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
    print("PASS restricted tools/list, arguments, annotations and billing field checks")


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
    check(set(skills) == {"deploy-app", "deploy-from-repo", "fix-my-site"}, "unexpected skills")
    for name, text in skills.items():
        calls = set(re.findall(r"`([a-z]+_[a-z_]+)`", text)) - {"pod_id", "deployment_id"}
        check(calls <= TOOLS.keys(), name + " references unavailable tools")
        if name == "fix-my-site":
            check(not calls & WRITES, "diagnosis must be read-only")
        else:
            expected = "deploy_pod" if name == "deploy-app" else "deploy_from_repo"
            check(calls & WRITES == {expected} and "get_pod" in calls and "`pod_id`" in text,
                  name + " must use the intended write and bind the target")
    print("PASS plugin identity, OAuth configuration, review coverage and skill routing")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tools", type=Path, help="Sanitized tools/list response from the restricted server")
    args = parser.parse_args()
    check_package(ROOT)
    if args.tools:
        check_server(json.loads(args.tools.read_text()))
    else:
        print("Server checks skipped. Supply --tools to check the serialized definitions.")
