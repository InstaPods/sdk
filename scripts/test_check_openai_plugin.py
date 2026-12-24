"""Offline regression checks. No credentials, connections or real pod data."""
import copy
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import check_openai_plugin as checker


class CandidateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "plugin"
        shutil.copytree(checker.ROOT, self.root)
        self.manifest = self.root / "plugin.json"

    def test_candidate(self):
        checker.check_package(self.root)

    def test_missing_file_list_case(self):
        data = json.loads(self.manifest.read_text())
        for case in data["extensions"]["com.openai"]["review"]["test_cases"]["positive"]:
            calls = case["tools_triggered"].split(", ")
            case["tools_triggered"] = ", ".join(n for n in calls if n != "list_files")
        self.manifest.write_text(json.dumps(data))
        with self.assertRaisesRegex(SystemExit, "missing positive coverage"):
            checker.check_package(self.root)

    def test_read_only_skills(self):
        for skill in ["check-my-apps", "fix-my-site", "find-app"]:
            file = self.root / "skills" / skill / "SKILL.md"
            original = file.read_text()
            with self.subTest(skill=skill), self.assertRaisesRegex(SystemExit, "must be read-only"):
                file.write_text(original + "Call `deploy_pod`.")
                checker.check_package(self.root)
            file.write_text(original)

    def test_missing_and_extra_tools(self):
        for names in [set(checker.PREVIOUS), set(checker.TOOLS) | {"create_pod"}]:
            with self.subTest(names=names), self.assertRaisesRegex(SystemExit, "missing tools"):
                checker.check_server({"tools": [{"name": n} for n in names]})

    def test_unexpected_sensitive_fields(self):
        for tool, extra in [("list_databases", "password"), ("list_databases", "user"),
                            ("list_env_names", "values"), ("list_files", "content"),
                            ("list_backups", "download_url"), ("list_domains", "token")]:
            key, fields, nested = checker.LIST_FIELDS[tool]
            props = {n: {} for n in {"pod", "pod_id", "count"} | fields}
            item = ({"type": "object", "properties": {n: {} for n in nested}}
                    if nested else {"type": "string"})
            props[key] = {"type": "array", "items": item}
            checker.check_read_output(tool, {"properties": props})
            changed = copy.deepcopy(props)
            target = changed[key]["items"]["properties"] if nested else changed
            target[extra] = {"type": "string"}
            with self.subTest(tool=tool), self.assertRaisesRegex(SystemExit, "unexpected"):
                checker.check_read_output(tool, {"properties": changed})

    def test_earlier_contract_mismatch(self):
        payload = {"tools": [{"name": name} for name in checker.TOOLS]}
        earlier = {"tools": [{"name": name} for name in checker.PREVIOUS]}
        earlier["tools"][0]["description"] = "changed"
        with self.assertRaisesRegex(SystemExit, "differs from baseline"):
            checker.check_server(payload, earlier)

    def test_unsafe_confirmations(self):
        for name, flag in [("restart_pod", "confirmed"), ("create_backup", "confirmed"),
                           ("create_backup", "replace_manual_backups")]:
            for bad in [{"type": "string"}, {"type": "boolean", "default": True}]:
                fields = {"confirmed": {"type": "boolean"}, "replace_manual_backups": {"type": "boolean"}}
                fields[flag] = bad
                with self.subTest(name=name, flag=flag, bad=bad), self.assertRaisesRegex(SystemExit, "consent"):
                    checker.check_action_schema(name, {"properties": fields}, {})

    def test_no_unrelated_writes(self):
        data = json.loads(self.manifest.read_text())
        cases = data["extensions"]["com.openai"]["review"]["test_cases"]["positive"]
        case = next(c for c in cases if "deploy_pod" in c["tools_triggered"])
        case["tools_triggered"] += ", restart_pod"
        self.manifest.write_text(json.dumps(data))
        with self.assertRaisesRegex(SystemExit, case["description"][:10]):
            checker.check_package(self.root)

    def test_previous_backup_definition_is_pinned(self):
        current = {"tools": [{"name": name} for name in checker.TOOLS]}
        old = {"tools": [{"name": name} for name in checker.PREVIOUS]}
        for tool in current["tools"]:
            if tool["name"] == "list_backups":
                tool["description"] = "Backups from before this pod was created are not listed."
        with self.assertRaisesRegex(SystemExit, "list_backups differs from baseline"):
            checker.check_server(current, old)

    def test_unverified_write(self):
        data = json.loads(self.manifest.read_text())
        cases = data["extensions"]["com.openai"]["review"]["test_cases"]["positive"]
        case = next(c for c in cases if "deploy_pod" in c["tools_triggered"])
        for calls, reason in [("deploy_pod, get_pod", "verify the pod first"),
                              ("get_pod, deploy_pod, deploy_pod", "duplicate reviewer tool")]:
            case["tools_triggered"] = calls
            self.manifest.write_text(json.dumps(data))
            with self.subTest(calls=calls), self.assertRaisesRegex(SystemExit, reason):
                checker.check_package(self.root)

    def test_upload_requires_repository_check(self):
        path = self.root / "skills" / "deploy-app" / "SKILL.md"
        path.write_text(path.read_text().replace("`get_deployment`", "a status check"))
        with self.assertRaisesRegex(SystemExit, "check the deployment source"):
            checker.check_package(self.root)

    def test_check_deployment_source_before_backup(self):
        data = json.loads(self.manifest.read_text())
        cases = data["extensions"]["com.openai"]["review"]["test_cases"]["positive"]
        case = next(c for c in cases if "deploy_pod" in c["tools_triggered"])
        calls = case["tools_triggered"].split(", ")
        calls.remove("get_deployment")
        for wrong in (calls, calls + ["get_deployment"]):
            case["tools_triggered"] = ", ".join(wrong)
            self.manifest.write_text(json.dumps(data))
            with self.subTest(calls=wrong), self.assertRaisesRegex(SystemExit, "Back up a static site"):
                checker.check_package(self.root)

    def test_separate_backup_and_deploy(self):
        data = json.loads(self.manifest.read_text())
        cases = data["extensions"]["com.openai"]["review"]["test_cases"]["positive"]
        case = next(c for c in cases if "deploy_pod" in c["tools_triggered"])
        for key, value in [("tools_triggered", "get_pod, list_files, list_backups, deploy_pod, create_backup"),
                           ("prompt", "Do it all in one go."), ("expected_behavior", "Upload immediately.")]:
            old = case[key]
            case[key] = value
            self.manifest.write_text(json.dumps(data))
            with self.subTest(key=key), self.assertRaisesRegex(SystemExit, "Back up a static site"):
                checker.check_package(self.root)
            case[key] = old

    def test_setup_skills_require_checks_and_consent(self):
        for name, required in [("connect-domain", "check_domain"), ("add-database", "list_databases")]:
            p = self.root / "skills" / name / "SKILL.md"
            original = p.read_text()
            for word in (required, "confirmed", "pod_id"):
                p.write_text(original.replace("`" + word + "`", "omitted"))
                with self.subTest(name=name, word=word), self.assertRaisesRegex(SystemExit, "missing|bind"):
                    checker.check_package(self.root)

    def test_minimal_email_status(self):
        schema = {"properties": {"name": {"type": "string"}}}
        fields = {k: {"type": "string"} for k in ("pod", "pod_id", "status", "detail")}
        response = {"type": "object", "properties": fields, "required": list(fields)}
        checker.check_setup_schema("get_pod_email", schema, response)
        for extra in ("smtp_user", "recipient", "balance", "password"):
            changed = copy.deepcopy(response)
            changed["properties"][extra] = {"type": "string"}
            with self.subTest(extra=extra), self.assertRaisesRegex(SystemExit, "unexpected output"):
                checker.check_setup_schema("get_pod_email", schema, changed)

    def test_setup_has_no_implicit_consent(self):
        for name in ("add_database", "add_domain"):
            fields = {k: {"type": "string"} for k in checker.ADDITIONS[name]}
            fields["confirmed"] = {"type": "boolean", "default": True}
            with self.subTest(name=name), self.assertRaisesRegex(SystemExit, "unexpected confirmed"):
                checker.check_setup_schema(name, {"properties": fields}, {})

    def test_database_engine_allowlist(self):
        fields = {k: {"type": "string"} for k in checker.ADDITIONS["add_database"]}
        fields["confirmed"] = {"type": "boolean"}
        fields["type"]["enum"] = ["postgresql", "mysql", "redis", "unsupported"]
        with self.assertRaisesRegex(SystemExit, "unexpected database engines"):
            checker.check_setup_schema("add_database", {"properties": fields}, {})

    def test_review_workflows_use_matching_fixtures(self):
        data = json.loads(self.manifest.read_text())
        cases = data["extensions"]["com.openai"]["review"]["test_cases"]["positive"]
        # The older Node demo is ineligible for managed database installation.
        fixtures = {
            "deploy_from_repo": "review-demo-1",
            "add_database": "review-demo-1",
            "restart_pod": "review-demo-1",
            "deploy_pod": "reviewer-demo-site",
            "create_backup": "reviewer-demo-site",
            "add_domain": "reviewer-demo-site",
        }
        for tool, pod in fixtures.items():
            case, = [c for c in cases if tool in c["tools_triggered"].split(", ")]
            with self.subTest(tool=tool):
                self.assertIn(pod, case["prompt"])
                self.assertNotIn("reviewer-demo-node", case["prompt"])
        self.assertNotIn("startup errors", str(cases).lower())

    def test_feedback_counts_only(self):
        fields = {k: {"type": "string"} for k in ("name", "pod_id")}
        schema = {"properties": fields, "additionalProperties": False}
        counts = {s: {"type": "integer"} for s in ("new", "read", "resolved")}
        props = {"pod": {"type": "string"}, "pod_id": {"type": "string"}, "total": {"type": "integer"},
                 "counts": {"type": "object", "properties": counts, "required": list(counts)}}
        out = {"type": "object", "properties": props, "required": list(props)}
        checker.check_discovery_schema("list_feedback", schema, out)
        for extra in ("comment", "email", "share_url"):
            changed = copy.deepcopy(out)
            changed["properties"]["counts"]["properties"][extra] = {"type": "string"}
            with self.subTest(extra=extra), self.assertRaisesRegex(SystemExit, "unexpected response"):
                checker.check_discovery_schema("list_feedback", schema, changed)
        del fields["pod_id"]
        with self.assertRaisesRegex(SystemExit, "unexpected arguments"):
            checker.check_discovery_schema("list_feedback", schema, out)

    def test_catalog_filters(self):
        schema = {"properties": {"query": {"type": "string", "maxLength": 500}},
                  "additionalProperties": False}
        with self.assertRaisesRegex(SystemExit, "query limit"):
            checker.check_discovery_schema("list_apps", schema, {})
        schema["properties"]["price"] = {"type": "string"}
        with self.assertRaisesRegex(SystemExit, "unexpected arguments"):
            checker.check_discovery_schema("list_apps", schema, {})
