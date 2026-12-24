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
# All four additional reads take the pod name. Only list_files also takes a path.
ROUND_ONE_READS = {
    "list_domains": {"name"},
    "list_backups": {"name"},
    "list_files": {"name", "path"},
    "list_env_names": {"name"},
}
FIRST_TEN = {**ORIGINAL, **{name: {"name"} for name in ROUND_ONE_READS}}
OPERATIONS = {
    "list_databases": {"name"},
    "restart_pod": {"name", "pod_id", "confirmed"},
    "create_backup": {"name", "pod_id", "confirmed"},
}
ADDITIONS = {
    "get_pod_email": {"name"},
    "check_domain": {"name", "domain"},
    "add_domain": {"name", "pod_id", "domain", "confirmed"},
    "add_database": {"name", "pod_id", "type", "confirmed"},
}
PREVIOUS = {**FIRST_TEN, **OPERATIONS, **ADDITIONS}
DISCOVERY = {
    "list_apps": set(),
    "list_presets": set(),
    "list_regions": set(),
    "list_feedback": {"name", "pod_id"},
}
TOOLS = {**PREVIOUS, **DISCOVERY}
WRITE_SKILLS = {
    "deploy-app": "deploy_pod",
    "deploy-from-repo": "deploy_from_repo",
    "back-up-app": "create_backup",
    "restart-pod": "restart_pod",
    "add-database": "add_database",
    "connect-domain": "add_domain",
}
WRITES = set(WRITE_SKILLS.values())

# Explicit response fields for the new reads. A change here needs review even
# when the OAuth scope and the read-only annotation have stayed the same.
LIST_FIELDS = {
    "list_databases": ("databases", set(), {"type", "status"}),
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


def check_action_schema(name, schema, response):
    fields = schema["properties"]
    for flag in ["confirmed"] + (["replace_manual_backups"] if name == "create_backup" else []):
        check(fields[flag].get("type") == "boolean" and "default" not in fields[flag],
              name + " must use explicit boolean consent")
    expected = {"pod", "pod_id", "message"}
    if name == "create_backup":
        expected.update({"status", "trigger", "created_at", "replaces"})
    else:
        expected.update({"url", "restarted", "restarted_at"})
    check(set(response.get("properties", {})) == expected, name + " unexpected output fields")


def check_setup_schema(name, schema, response):
    fields = schema.get("properties", {})
    check(set(fields) == ADDITIONS[name], name + " unexpected arguments")
    for key, field in fields.items():
        expected = "boolean" if key == "confirmed" else "string"
        check(field.get("type") == expected and "default" not in field, name + " unexpected " + key)
    if name == "add_database":
        check(set(fields["type"].get("enum", [])) == {"postgresql", "mysql", "redis"},
              "unexpected database engines")

    def shape(obj, strings, extra=None, optional=()):
        props = obj.get("properties", {})
        types = dict.fromkeys(strings.split(), "string")
        types.update(extra or {})
        check(obj.get("type") == "object"
              and {k: v.get("type") for k, v in props.items()} == types
              and set(obj.get("required", ())) == types.keys() - set(optional),
              name + " unexpected output fields or types")
        return props

    if name == "get_pod_email":
        shape(response, "pod pod_id status detail")
    elif name == "add_database":
        shape(response, "pod pod_id status type env_name message")
    else:
        if name == "add_domain":
            out = shape(response, "pod pod_id domain status message", {"dns": "object"})
        else:
            out = shape(response, "pod pod_id domain status ssl_status detail ownership_record routing_record",
                        {"live": "boolean", "automatic_checks": "boolean", "dns_checked": "boolean",
                         "dns": "object"}, optional={"dns"})
        dns = shape(out["dns"], "zone dns_provider",
                    {"records": "array", "notes": "array", "alternative": "object"},
                    optional={"dns_provider", "alternative"})
        shape(dns["records"].get("items", {}), "purpose type name value")
        shape(dns["alternative"], "purpose type name value")
        check(dns["notes"].get("items", {}).get("type") == "string", "unexpected DNS notes")


def check_discovery_schema(name, schema, response):
    inputs = schema.get("properties", {})
    allowed = {"query"} if name == "list_apps" else DISCOVERY[name]
    check(schema.get("additionalProperties") is False and set(inputs) == allowed
          and all(f.get("type") == "string" for f in inputs.values()), name + " unexpected arguments")
    if name == "list_apps":
        check(inputs["query"].get("maxLength") == 100, "catalog query limit")

    def fields(obj, expected, optional=()):
        props = obj.get("properties", {})
        check(obj.get("type") == "object"
              and {k: v.get("type") for k, v in props.items()} == expected
              and set(obj.get("required", ())) == expected.keys() - set(optional),
              name + " unexpected response fields")
        return props

    if name == "list_feedback":
        props = fields(response, {"pod": "string", "pod_id": "string", "total": "integer", "counts": "object"})
        fields(props["counts"], dict.fromkeys(("new", "read", "resolved"), "integer"))
        return

    key = name.removeprefix("list_")
    top = {key: "array", "count": "integer"}
    if name == "list_apps":
        top.update({"total": "integer", "note": "string"})
    items = fields(response, top, optional={"note"})[key].get("items", {})
    shape = {
        "list_apps": {"slug": "string", "name": "string", "purpose": "string",
                      "category": "string", "alternative_to": "array"},
        "list_presets": {"preset": "string", "name": "string", "runs": "string",
                         "identified_by": "array", "accepts_files": "boolean"},
        "list_regions": {"slug": "string", "area": "string"},
    }
    for prop in fields(items, shape[name]).values():
        if prop["type"] == "array":
            check(prop.get("items", {}).get("type") == "string", name + " unexpected item type")


def check_server(payload, baseline=None):
    tools = tool_map(payload)
    if baseline is not None:
        original = tool_map(baseline)
        check(original.keys() == PREVIOUS.keys(), "expected the previous seventeen-tool baseline")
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
        if name == "list_backups":
            check(tool.get("description") and "before this pod was created are not listed" not in tool["description"],
                  "list_backups must account for inherited history")
        if name in ROUND_ONE_READS:
            check(inputs == ROUND_ONE_READS[name], name + " unexpected read arguments")
            check(tool.get("description") and tool.get("outputSchema", {}).get("type") == "object",
                  name + " missing description or output schema")
            check_read_output(name, tool["outputSchema"])
        check(not inputs.intersection({"plan", "region", "preset", "branch", "subdirectory"}),
              name + " unexpected provisioning or branch arguments")
        if name in WRITES or name in OPERATIONS:
            optional = {"replace_manual_backups"} if name == "create_backup" else set()
            check(inputs == required | optional, name + " unexpected arguments")
        if name in DISCOVERY:
            check_discovery_schema(name, schema, tool.get("outputSchema", {}))
        if name in ADDITIONS:
            check_setup_schema(name, schema, tool.get("outputSchema", {}))
        if name == "list_databases":
            check_read_output(name, tool.get("outputSchema", {}))
        if name in ("create_backup", "restart_pod"):
            check_action_schema(name, schema, tool.get("outputSchema", {}))
        hints = tool["annotations"]
        check(hints["readOnlyHint"] is (name not in WRITES), name + " readOnlyHint")
        check(hints["destructiveHint"] is (name in WRITES), name + " destructiveHint")
        check(hints["openWorldHint"] is (name in WRITES or name == "check_domain"), name + " openWorldHint")
        check(hints.get("idempotentHint") is (name not in WRITES or name == "deploy_pod"), name + " idempotentHint")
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
    tested_writes = set()
    for case in cases["positive"]:
        calls = [n.strip() for n in case["tools_triggered"].split(",")]
        names = set(calls)
        check(len(calls) == len(names), "duplicate reviewer tool")
        writes = names & WRITES
        check(names <= TOOLS.keys(), case["description"])
        if len(writes) > 1:
            # A manual backup may precede a file update only with two decisions.
            check(writes == {"create_backup", "deploy_pod"}
                  and {"get_deployment", "list_backups"} <= names
                  and calls.index("get_deployment") < calls.index("create_backup")
                  and calls.index("list_backups") < calls.index("create_backup") < calls.index("deploy_pod")
                  and "separately" in case["prompt"] and "nonzero" in case["expected_behavior"],
                  case["description"])
        for write in writes:
            check("get_pod" in names and calls.index("get_pod") < calls.index(write),
                  "write case must verify the pod first")
        check(not writes & tested_writes, "repeat write in reviewer cases")
        tested_writes.update(writes)
        covered |= names
    # Keep the two standalone discovery questions outside the five imported
    # review cases. Neither requires a write or an account inventory.
    extra = json.loads(Path(__file__).with_name("openai-discovery-cases.json").read_text())
    check(len(extra) == 2 and {c["tools_triggered"] for c in extra} == {"list_apps", "list_regions"}
          and all(c["prompt"] and c["expected_behavior"] for c in extra), "discovery cases")
    check(covered | {c["tools_triggered"] for c in extra} == TOOLS.keys(), "missing positive coverage")
    check(all(not c.get("tools_triggered") for c in cases["negative"]), "unexpected negative call")
    skills = {p.parent.name: p.read_text() for p in (root / "skills").glob("*/SKILL.md")}
    read_skills = {
        "find-app": {"list_apps", "list_presets", "list_regions", "list_pods", "get_pod"},
        "check-my-apps": {"list_pods", "get_pod", "list_domains", "list_backups", "list_feedback"},
        "fix-my-site": {"get_pod", "get_logs", "get_deployment", "list_files", "list_env_names", "list_databases", "get_pod_email"},
    }
    check(set(skills) == set(read_skills) | set(WRITE_SKILLS), "unexpected skills")
    for name, text in skills.items():
        fields = {"pod_id", "deployment_id", "created_at", "replace_manual_backups", "dns_checked"}
        calls = set(re.findall(r"`([a-z]+_[a-z_]+)`", text)) - fields
        check(calls <= TOOLS.keys(), name + " references unavailable tools")
        if name in read_skills:
            check(not calls & WRITES, name + " must be read-only")
            if name == "check-my-apps":
                check("`pod_id`" in text, "feedback must bind the original pod")
            check(read_skills[name] <= calls, name + " is missing a required read")
        else:
            expected = WRITE_SKILLS[name]
            check(calls & WRITES == {expected} and "get_pod" in calls and "`pod_id`" in text,
                  name + " must use the intended write and bind the target")
            if expected in OPERATIONS or expected in ADDITIONS:
                check("`confirmed`" in text, "missing explicit action confirmation")
            if name == "deploy-app":
                check("get_deployment" in calls, "check the deployment source before a file upload")
            if name == "connect-domain":
                check({"list_domains", "check_domain"} <= calls, "missing domain checks")
            if name == "add-database":
                check({"list_databases", "list_env_names"} <= calls, "missing database checks")
            if name == "back-up-app":
                check("list_backups" in calls and "`replace_manual_backups`" in text
                      and "`created_at`" in text, "missing backup review, permission or tracking")
    print("PASS plugin identity, OAuth configuration, review coverage and skill routing")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tools", type=Path, help="Sanitized tools/list response from the restricted server")
    parser.add_argument("--previous-tools", type=Path,
                        help="Check the existing definitions against the seventeen-tool response")
    args = parser.parse_args()
    if args.previous_tools and not args.tools:
        parser.error("--previous-tools requires --tools")
    check_package(ROOT)
    if args.tools:
        check_server(json.loads(args.tools.read_text()),
                     json.loads(args.previous_tools.read_text()) if args.previous_tools else None)
    else:
        print("Server checks skipped. Supply --tools to check the serialized definitions.")
