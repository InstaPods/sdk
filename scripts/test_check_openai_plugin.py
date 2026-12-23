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

    def test_missing_backup_case(self):
        data = json.loads(self.manifest.read_text())
        for case in data["extensions"]["com.openai"]["review"]["test_cases"]["positive"]:
            calls = case["tools_triggered"].split(", ")
            case["tools_triggered"] = ", ".join(n for n in calls if n != "list_backups")
        self.manifest.write_text(json.dumps(data))
        with self.assertRaisesRegex(SystemExit, "missing positive coverage"):
            checker.check_package(self.root)

    def test_read_only_skills(self):
        for skill in ["check-my-apps", "fix-my-site"]:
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

    def test_no_combined_writes(self):
        data = json.loads(self.manifest.read_text())
        cases = data["extensions"]["com.openai"]["review"]["test_cases"]["positive"]
        case = next(c for c in cases if "deploy_pod" in c["tools_triggered"])
        case["tools_triggered"] += ", restart_pod"
        self.manifest.write_text(json.dumps(data))
        with self.assertRaisesRegex(SystemExit, case["description"][:10]):
            checker.check_package(self.root)

    def test_unsafe_backup_description(self):
        current = {"tools": [{"name": name} for name in checker.PREVIOUS]}
        old = copy.deepcopy(current)
        for tool in current["tools"]:
            if tool["name"] == "list_backups":
                tool["description"] = "Backups from before this pod was created are not listed."
        with self.assertRaisesRegex(SystemExit, "inherited history"):
            checker.check_server(current, old)
