from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "eval.py"
if str(MODULE_PATH.parent) not in sys.path:
    sys.path.insert(0, str(MODULE_PATH.parent))
SPEC = importlib.util.spec_from_file_location("skill_eval", MODULE_PATH)
skill_eval = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(skill_eval)


class FrontmatterIntegrationTests(unittest.TestCase):
    def run_skill(self, frontmatter: str, *, no_site: bool = False) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / "demo"
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text(
                f"---\n{frontmatter}\n---\n" + "\n".join(f"Step {i}: inspect input." for i in range(12)) + "\n## Output\nReturn the result.\n",
                encoding="utf-8",
            )
            command = [sys.executable]
            if no_site:
                command.append("-S")
            return subprocess.run(command + [str(MODULE_PATH), str(skill_dir), "--ci"], capture_output=True, text=True, check=False, timeout=5)

    def test_ci_valid_folded_description_and_nested_metadata(self) -> None:
        result = self.run_skill('name: demo\ndescription: >-\n  Use when parsing YAML:\n  preserve a # character.\nlicense: "MIT: custom # note"\nmetadata:\n  author: example-org\n  version: "1.0"\n  note: "a: b # c"\nallowed-tools: Bash(git:*) Bash(jq:*) Read')
        self.assertEqual(result.stderr, "")
        payload = json.loads(result.stdout)
        self.assertEqual(payload["findings"]["error_findings"], [])
        self.assertFalse(any(f["rule_id"] in ("1.3", "1.4", "1.5") for f in payload["findings"]["warning_findings"]))
        self.assertNotEqual(result.returncode, 1)

    def test_ci_malformed_and_nonstring_frontmatter_fail(self) -> None:
        cases = (
            ("name: [unclosed", "YAML parse error"),
            ("? [a, b]\n: value", "YAML parse error"),
            ("- name: demo", "instead of a mapping"),
            ("name: demo\ndescription: [Use when testing]", "description must be"),
            ("name: 2048\ndescription: Use when testing.", "quote YAML scalar values"),
            ("name: yes\ndescription: Use when testing.", "quote YAML scalar values"),
            ("name: demo\ndescription: Use when testing.\nallowed-tools: [Read]", "allowed-tools must be"),
            ("name: demo\ndescription: Use when testing.\nmetadata:\n  version: 1.0", "both key and value must be strings"),
            ("metadata: {date: 2026-13-01}", "invalid scalar value"),
            ("metadata: {date: !!timestamp nope}", "invalid scalar value"),
            ("metadata: {value: !!float nope}", "invalid scalar value"),
            ("metadata: {value: !!int nope}", "invalid scalar value"),
            ("!!python/object/apply:os.system ['echo unsafe']", "YAML parse error"),
        )
        for frontmatter, expected in cases:
            with self.subTest(frontmatter=frontmatter):
                result = self.run_skill(frontmatter)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stderr, "")
                errors = json.loads(result.stdout)["findings"]["error_findings"]
                self.assertTrue(any(expected in finding["message"] for finding in errors), errors)

    def test_missing_pyyaml_fails_with_install_instruction(self) -> None:
        result = self.run_skill("name: demo\ndescription: Use when testing.", no_site=True)
        self.assertEqual(result.returncode, 3)
        self.assertEqual(result.stdout, "")
        self.assertIn("Missing required dependency PyYAML", result.stderr)
        self.assertIn("requirements.txt", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_deeply_nested_yaml_returns_structured_error(self) -> None:
        result = self.run_skill("name: demo\ndescription: Use when testing.\nmetadata: " + "[" * 600 + "x" + "]" * 600)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "")
        errors = json.loads(result.stdout)["findings"]["error_findings"]
        self.assertTrue(any("nesting exceeds the parser limit" in finding["message"] for finding in errors))

    def test_yaml_aliases_do_not_expand_in_diagnostics(self) -> None:
        lines = ["name: demo", "description: Use when testing.", "metadata:", "  a0: &a0 [x]"]
        for level in range(1, 6):
            lines.append(f"  a{level}: &a{level} [" + ", ".join([f"*a{level - 1}"] * 10) + "]")
        result = self.run_skill("\n".join(lines))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "")
        self.assertLess(len(result.stdout), 10000)
        errors = json.loads(result.stdout)["findings"]["error_findings"]
        self.assertEqual(len(errors), 6)
        self.assertTrue(all(finding["rule_id"] == "1.4" for finding in errors))

    def test_yaml_merge_expansion_is_bounded_before_construction(self) -> None:
        keys = ", ".join(f"k{index}: v" for index in range(200))
        lines = ["name: demo", "description: Use when testing.", "metadata:", f"  a0: &a0 {{{keys}}}"]
        for level in range(1, 7):
            lines.append(f"  a{level}: {{<<: [" + ", ".join(["*a0"] * 10) + "]}")
        result = self.run_skill("\n".join(lines))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "")
        self.assertLess(len(result.stdout), 10000)
        errors = json.loads(result.stdout)["findings"]["error_findings"]
        self.assertTrue(any("merge expansion exceeds parser resource limit" in finding["message"] for finding in errors))

    def test_nested_yaml_merge_aliases_stay_bounded(self) -> None:
        lines = ["name: demo", "description: Use when testing.", "metadata:", "  a0: &a0 {x: y}"]
        for level in range(1, 6):
            lines.append(f"  a{level}: &a{level} {{<<: [" + ", ".join([f"*a{level - 1}"] * 10) + "]}")
        result = self.run_skill("\n".join(lines))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "")
        self.assertLess(len(result.stdout), 10000)

    def test_benign_yaml_metadata_merge_remains_valid(self) -> None:
        result = self.run_skill('name: demo\ndescription: Use when testing.\nmetadata:\n  <<: {author: example-org, version: "1.0"}\n  note: custom')
        self.assertEqual(result.stderr, "")
        self.assertEqual(json.loads(result.stdout)["findings"]["error_findings"], [])

    def test_recursive_yaml_merge_returns_structured_error(self) -> None:
        result = self.run_skill("name: demo\ndescription: Use when testing.\nmetadata: &meta {<<: *meta}")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "")
        errors = json.loads(result.stdout)["findings"]["error_findings"]
        self.assertTrue(any("recursive YAML merge" in finding["message"] for finding in errors))


class EvalMCPTests(unittest.TestCase):
    def make_skill_dir(self, body: str, script_content: str | None = None, script_name: str = "helper.py") -> Path:
        tmp = Path(tempfile.mkdtemp())
        skill_dir = tmp / "skill-eval"
        skill_dir.mkdir()
        skill_text = """---
name: skill-eval
description: Evaluate skills. Use when validating a skill package.
---

""" + body
        (skill_dir / "SKILL.md").write_text(skill_text, encoding="utf-8")
        if script_content is not None:
            scripts_dir = skill_dir / "scripts"
            scripts_dir.mkdir()
            (scripts_dir / script_name).write_text(script_content, encoding="utf-8")
        return skill_dir

    def test_flags_blocked_mcp_namespace_as_error(self) -> None:
        """A blocked MCP namespace (github) should produce a 3.7 ERROR with CLI suggestion."""
        skill_dir = self.make_skill_dir("Call mcp__github_get_pull_request to fetch the PR.")
        findings = skill_eval.evaluate(str(skill_dir))
        mcp_findings = [f for f in findings if f.check_id == "3.7"]
        self.assertTrue(any(f.severity == "ERROR" for f in mcp_findings), mcp_findings)
        self.assertTrue(any("gh" in f.message for f in mcp_findings), mcp_findings)

    def test_allows_explicit_mcp_negation(self) -> None:
        """Negation context should suppress MCP findings."""
        skill_dir = self.make_skill_dir("Do not use MCP servers. Use gh instead.")
        findings = skill_eval.evaluate(str(skill_dir))
        mcp_findings = [f for f in findings if f.check_id == "3.7"]
        self.assertEqual(mcp_findings, [])

    def test_allows_figma_mcp_namespace(self) -> None:
        """Allowed namespace (figma) should produce no 3.7 finding."""
        skill_dir = self.make_skill_dir("Use mcp__figma_get_design_context to read the frame.")
        findings = skill_eval.evaluate(str(skill_dir))
        mcp_findings = [f for f in findings if f.check_id == "3.7"]
        self.assertEqual(mcp_findings, [])

    def test_flags_mcp_reference_in_script(self) -> None:
        skill_dir = self.make_skill_dir(
            "Use scripts when needed.",
            "#!/usr/bin/env python3\nif __name__ == \"__main__\":\n    print('call mcp__github_pull_request_read')\n",
        )
        findings = skill_eval.evaluate(str(skill_dir))
        mcp_findings = [f for f in findings if f.check_id == "3.7"]
        self.assertTrue(any("scripts/helper.py" in f.message for f in mcp_findings), mcp_findings)

    def test_ignores_mcp_reference_in_non_entrypoint_helper_module(self) -> None:
        skill_dir = self.make_skill_dir(
            "Use scripts when needed.",
            "PATTERN = 'mcp__github_pull_request_read'\n",
        )
        findings = skill_eval.evaluate(str(skill_dir))
        mcp_findings = [f for f in findings if f.check_id == "3.7"]
        self.assertEqual(mcp_findings, [])

    def test_ci_mode_emits_single_json_object(self) -> None:
        skill_dir = self.make_skill_dir("Use when validating a skill package.")
        completed = subprocess.run(
            [sys.executable, str(MODULE_PATH), str(skill_dir), "--ci"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.stderr, "")
        self.assertIn(completed.returncode, (0, 1, 2))
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["schema_version"], "1.0")
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["skill_name"], "skill-eval")
        self.assertIn("findings", payload)
        self.assertIn("error_findings", payload["findings"])
        self.assertIn("warning_findings", payload["findings"])
        self.assertIn("total", payload["findings"])
        self.assertIn("checks_overview", payload)
        self.assertIn("checks_total", payload["checks_overview"])
        self.assertIn("checks_passed", payload["checks_overview"])
        self.assertIn("checks_failed", payload["checks_overview"])
        self.assertIn("metadata", payload)
        self.assertIn("skill_content", payload)
        self.assertIn("supporting_context", payload)
        self.assertIn("overall_tier", payload)
        self.assertIsInstance(payload["findings"]["error_findings"], list)
        self.assertIsInstance(payload["findings"]["warning_findings"], list)
        self.assertIsInstance(payload["metadata"]["script_types"], list)

    def test_output_evals_are_optional_static_data_with_private_inputs(self) -> None:
        skill_dir = self.make_skill_dir("Use when evaluating skills.\n\n## Output\n\nReturn a JSON report.\n")
        baseline = skill_eval.evaluate(str(skill_dir))
        baseline_payload = skill_eval.build_json_result(skill_dir / "SKILL.md", baseline)
        self.assertEqual(baseline_payload["metadata"]["output_evals"], {"measurement": "not_run", "files": []})
        fixture_dir = skill_dir / "evals/files"
        fixture_dir.mkdir(parents=True)
        sentinel = "PRIVATE_OUTPUT_CASE_SENTINEL"
        (fixture_dir / "input.csv").write_text(sentinel, encoding="utf-8")
        manifest = {"skill_name": "skill-eval", "evals": [{"id": 1, "prompt": sentinel,
                    "expected_output": sentinel, "assertions": [sentinel], "files": ["evals/files/input.csv"]}]}
        manifest_path = skill_dir / "evals/evals.json"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        findings = skill_eval.evaluate(str(skill_dir))
        payload = skill_eval.build_json_result(skill_dir / "SKILL.md", findings)
        self.assertEqual([(item.check_id, item.severity) for item in findings],
                         [(item.check_id, item.severity) for item in baseline])
        self.assertEqual(payload["overall_score"], baseline_payload["overall_score"])
        self.assertEqual(payload["metadata"]["output_evals"]["files"], [{"path": "evals/evals.json", "valid": True,
                         "eval_count": 1, "assertion_count": 1, "input_file_count": 1}])
        self.assertNotIn(sentinel, json.dumps(payload))
        manifest["evals"][0]["id"] = True
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        invalid = [item for item in skill_eval.evaluate(str(skill_dir)) if item.check_id == "4.10"]
        self.assertEqual(len(invalid), 1)
        self.assertEqual(invalid[0].severity, "WARN")
        self.assertIn("evaluator policy", invalid[0].reason)

    def test_declaring_script_as_eval_input_preserves_security_checks(self) -> None:
        skill_dir = self.make_skill_dir("## Output\nReturn a JSON report.\n",
                                       'if __name__ == "__main__":\n    print("mcp__github_pull_request_read")\n')
        (skill_dir / "evals").mkdir()
        (skill_dir / "evals/evals.json").write_text(json.dumps({
            "skill_name": "skill-eval", "evals": [{"id": 1, "prompt": "Review the input.",
                "expected_output": "A report.", "files": ["scripts/helper.py"]}],
        }), encoding="utf-8")
        findings = skill_eval.evaluate(str(skill_dir))
        self.assertTrue(any(item.check_id == "3.7" and item.severity == "ERROR" for item in findings))
        payload = skill_eval.build_json_result(skill_dir / "SKILL.md", findings)
        self.assertNotIn("mcp__github_pull_request_read", payload["supporting_context"])
        self.assertTrue(payload["metadata"]["output_evals"]["files"][0]["valid"])

    def test_ci_mode_includes_core_evaluation_fields(self) -> None:
        skill_dir = self.make_skill_dir("Use when validating a skill package.")
        completed = subprocess.run(
            [sys.executable, str(MODULE_PATH), str(skill_dir), "--ci"],
            capture_output=True,
            text=True,
            check=False,
        )
        payload = json.loads(completed.stdout)
        self.assertIn("overall_score", payload)
        self.assertIn("summary", payload)
        self.assertIn("file_count", payload["metadata"])
        self.assertIn("line_count", payload["metadata"])
        # skill_description and skill_compatibility removed — not evaluation data
        self.assertNotIn("skill_description", payload)
        self.assertNotIn("skill_compatibility", payload)

    def test_discouraged_runtime_is_soft_warning(self) -> None:
        skill_dir = self.make_skill_dir(
            "Use when validating a skill package.",
            "console.log('hello')\n",
            script_name="helper.js",
        )
        completed = subprocess.run(
            [sys.executable, str(MODULE_PATH), str(skill_dir), "--ci"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertIn(completed.returncode, (1, 2))
        payload = json.loads(completed.stdout)
        all_items = payload["findings"]["error_findings"] + payload["findings"]["warning_findings"]
        runtime_issues = [item for item in all_items if item["rule_id"] == "1.11"]
        self.assertTrue(runtime_issues, all_items)
        self.assertIn(".js", payload["metadata"]["unsupported_script_types"])

    def test_flags_long_inline_code_as_token_warning(self) -> None:
        body = """Use when validating a skill package.

```bash
echo one
echo two
echo three
echo four
echo five
echo six
```
"""
        skill_dir = self.make_skill_dir(body)
        findings = skill_eval.evaluate(str(skill_dir))
        self.assertTrue(any(f.check_id == "3.1" for f in findings), findings)

    def test_flags_missing_success_criteria(self) -> None:
        body = """Use when validating a skill package.

## Process

1. Read the skill.
2. Review it carefully.
3. Continue as needed.
"""
        skill_dir = self.make_skill_dir(body)
        findings = skill_eval.evaluate(str(skill_dir))
        self.assertTrue(any(f.check_id == "4.6" for f in findings), findings)

    def test_flags_argument_without_default_behavior(self) -> None:
        body = """Use when validating a skill package.

## Input

- `--target`

## Process

Run the script with `--target` and summarize the result.

## Output

Return a short summary.
"""
        skill_dir = self.make_skill_dir(body)
        findings = skill_eval.evaluate(str(skill_dir))
        self.assertTrue(any(f.check_id == "4.4" for f in findings), findings)

    def test_ci_json_has_no_old_format_keys(self) -> None:
        """Ensure the new JSON output doesn't contain old format keys."""
        skill_dir = self.make_skill_dir("Use when validating a skill package.")
        completed = subprocess.run(
            [sys.executable, str(MODULE_PATH), str(skill_dir), "--ci"],
            capture_output=True,
            text=True,
            check=False,
        )
        payload = json.loads(completed.stdout)
        self.assertNotIn("deterministic", payload)
        self.assertNotIn("llm_analysis", payload)
        self.assertNotIn("quality_tier", payload)
        self.assertNotIn("skill_description", payload)
        self.assertNotIn("skill_compatibility", payload)
        self.assertNotIn("total_findings", payload)
        self.assertNotIn("error_findings", payload)
        self.assertNotIn("warning_findings", payload)
        self.assertNotIn("checks_passed", payload)
        self.assertNotIn("checks_total", payload)

    def test_ci_json_findings_counts_are_consistent(self) -> None:
        """Verify that findings.total == len(errors) + len(warnings)."""
        skill_dir = self.make_skill_dir("Use when validating a skill package.")
        completed = subprocess.run(
            [sys.executable, str(MODULE_PATH), str(skill_dir), "--ci"],
            capture_output=True,
            text=True,
            check=False,
        )
        payload = json.loads(completed.stdout)
        findings = payload["findings"]
        error_count = len(findings["error_findings"])
        warning_count = len(findings["warning_findings"])
        self.assertEqual(findings["total"], error_count + warning_count)

    def test_ci_json_checks_passed_plus_findings_equals_total(self) -> None:
        """Verify checks_passed + checks_failed == checks_total."""
        skill_dir = self.make_skill_dir("Use when validating a skill package.")
        completed = subprocess.run(
            [sys.executable, str(MODULE_PATH), str(skill_dir), "--ci"],
            capture_output=True,
            text=True,
            check=False,
        )
        payload = json.loads(completed.stdout)
        overview = payload["checks_overview"]
        self.assertEqual(
            overview["checks_passed"] + overview["checks_failed"],
            overview["checks_total"],
        )

    def test_ci_json_rule_ids_are_numeric(self) -> None:
        """Verify all rule_ids are numeric format (e.g. '1.3', '4.6')."""
        skill_dir = self.make_skill_dir("Use when validating a skill package.")
        completed = subprocess.run(
            [sys.executable, str(MODULE_PATH), str(skill_dir), "--ci"],
            capture_output=True,
            text=True,
            check=False,
        )
        payload = json.loads(completed.stdout)
        findings = payload["findings"]
        all_items = findings["error_findings"] + findings["warning_findings"]
        import re
        for item in all_items:
            self.assertRegex(item["rule_id"], r"^\d+\.\d+$", f"rule_id {item['rule_id']!r} is not numeric")
            self.assertIn("message", item)
            self.assertIn("reason", item)

    def test_ci_json_with_errors_has_correct_structure(self) -> None:
        """Test that a skill with errors produces correctly grouped findings."""
        # Write directly to include a non-standard field in frontmatter
        # Use an unknown field (not a CC extension) to trigger an ERROR
        tmp = Path(tempfile.mkdtemp())
        skill_dir = tmp / "test-skill"
        skill_dir.mkdir()
        (skill_dir / "SKILL.md").write_text(
            "---\nname: test-skill\ndescription: Use when testing.\ncustom_field: value\n---\n\nUse when testing.\n",
            encoding="utf-8",
        )
        completed = subprocess.run(
            [sys.executable, str(MODULE_PATH), str(skill_dir), "--ci"],
            capture_output=True,
            text=True,
            check=False,
        )
        payload = json.loads(completed.stdout)
        error_findings = payload["findings"]["error_findings"]
        self.assertGreater(len(error_findings), 0)
        error_item = error_findings[0]
        self.assertIn("rule_id", error_item)
        self.assertIn("message", error_item)
        self.assertIn("reason", error_item)
        # severity is not a per-item field (items are grouped by severity)
        self.assertNotIn("severity", error_item)


# Import individual check functions for targeted testing
from tier4 import check_4_3, check_4_5, check_4_6, check_4_8
from tier1 import check_1_8, check_1_10
from tier2 import check_2_4
from tier3 import check_3_1
from common import diagnose_frontmatter_failure, parse_frontmatter
from extract import _is_library_or_test_file


class Test43ContextAwareNegatives(unittest.TestCase):
    """Tests for CRITICAL #1: 4.3 false positive reduction."""

    def test_flags_true_negative_only(self) -> None:
        """A genuine negative-only instruction without positive alternative."""
        body = "Don't do that."
        findings = check_4_3(body)
        self.assertTrue(any(f.check_id == "4.3" for f in findings))

    def test_skips_negative_with_positive_alternative(self) -> None:
        """When a positive alternative is nearby, don't flag."""
        body = "Don't use rm. Use trash-cli instead."
        findings = check_4_3(body)
        self.assertEqual([f for f in findings if f.check_id == "4.3"], [])

    def test_skips_inside_fenced_code_block(self) -> None:
        """Lines inside code blocks should not be flagged."""
        body = "Some text.\n```\n// DO NOT DO THIS - defeats parallelization\n```\nMore text."
        findings = check_4_3(body)
        self.assertEqual([f for f in findings if f.check_id == "4.3"], [])

    def test_skips_explanatory_negative(self) -> None:
        """Third-person explanatory uses like 'things that don't need' should not be flagged."""
        body = "Some tasks that don't need built output from dependencies."
        findings = check_4_3(body)
        self.assertEqual([f for f in findings if f.check_id == "4.3"], [])

    def test_skips_security_prohibition(self) -> None:
        """Security prohibitions like 'never expose tokens' don't need alternatives."""
        body = "Never expose API tokens in logs."
        findings = check_4_3(body)
        self.assertEqual([f for f in findings if f.check_id == "4.3"], [])

    def test_skips_bold_section_header(self) -> None:
        """Bold-only section headers like '**Do NOT:**' should not be flagged."""
        body = "**Do NOT:**"
        findings = check_4_3(body)
        self.assertEqual([f for f in findings if f.check_id == "4.3"], [])

    def test_wider_context_window_catches_alternative(self) -> None:
        """Positive alternative 4 lines away should still be found."""
        body = "Don't hard-code values.\n\n\n\nAlways use configuration files instead."
        findings = check_4_3(body)
        self.assertEqual([f for f in findings if f.check_id == "4.3"], [])

    def test_wrong_correct_pattern(self) -> None:
        """'WRONG: ... CORRECT: ...' patterns should not be flagged."""
        body = "Don't do X.\n\n// CORRECT - use Y\nUse Y to handle this."
        findings = check_4_3(body)
        self.assertEqual([f for f in findings if f.check_id == "4.3"], [])


class Test48MinimumContent(unittest.TestCase):
    """Tests for CRITICAL #2: minimum content/substance gate."""

    def test_flags_redirect_skill(self) -> None:
        """A redirect skill with few lines should get an ERROR."""
        body = "Read the following documentation:\n1. See docs at /path/to/docs"
        findings = check_4_8(body, has_scripts=False)
        self.assertTrue(any(f.check_id == "4.8" and f.severity == "ERROR" for f in findings))

    def test_flags_thin_skill_without_scripts(self) -> None:
        """A very short skill body with no scripts gets a WARN."""
        body = "Do the thing.\nThen do another thing."
        findings = check_4_8(body, has_scripts=False)
        self.assertTrue(any(f.check_id == "4.8" and f.severity == "WARN" for f in findings))

    def test_passes_sufficient_content(self) -> None:
        """A skill with enough non-blank lines should pass."""
        body = "\n".join(f"Step {i}: Do something important." for i in range(15))
        findings = check_4_8(body, has_scripts=False)
        self.assertEqual(findings, [])

    def test_thin_skill_with_scripts_not_flagged(self) -> None:
        """A short body with scripts should not be flagged (scripts handle the logic)."""
        body = "Run the helper script.\nCheck the output."
        findings = check_4_8(body, has_scripts=True)
        self.assertEqual(findings, [])


class Test11FrontmatterDiagnostics(unittest.TestCase):
    """Tests for CRITICAL #3: specific frontmatter parse error messages."""

    def test_no_delimiters(self) -> None:
        msg = diagnose_frontmatter_failure("# Just a heading\nSome content.")
        self.assertIn("no YAML frontmatter delimiters", msg)

    def test_encoding_artifacts(self) -> None:
        msg = diagnose_frontmatter_failure("§---\nname: test\n---\nBody.")
        self.assertIn("encoding artifacts", msg)

    def test_no_closing_delimiter(self) -> None:
        msg = diagnose_frontmatter_failure("---\nname: test\nSome content without closing.")
        self.assertIn("no closing", msg)

    def test_empty_file(self) -> None:
        msg = diagnose_frontmatter_failure("")
        self.assertIn("empty", msg)


class Test45IdempotentOperations(unittest.TestCase):
    """Tests for CRITICAL #4: 4.5 false positive reduction."""

    def test_skips_headings(self) -> None:
        """Headings like '# GH PR Create' should not be flagged."""
        body = "# GH PR Create\n\nCreate a PR with proper linking."
        findings = check_4_5(body)
        self.assertEqual([f for f in findings if f.check_id == "4.5"], [])

    def test_flags_unguarded_create(self) -> None:
        """An actual gh pr create without guard should be flagged."""
        body = "Run:\ngh pr create --title 'fix'"
        findings = check_4_5(body)
        self.assertTrue(any(f.check_id == "4.5" for f in findings))

    def test_skips_guarded_by_check(self) -> None:
        """Operations with idempotency guards should not be flagged."""
        body = "Check if PR already exists.\nIf not, run gh pr create --title 'fix'."
        findings = check_4_5(body)
        self.assertEqual([f for f in findings if f.check_id == "4.5"], [])

    def test_search_post_not_flagged(self) -> None:
        """curl POST for search operations should not be flagged (idempotent)."""
        body = "Use search endpoint:\ncurl -X POST /api/search -d '{\"query\": \"test\"}'"
        findings = check_4_5(body)
        self.assertEqual([f for f in findings if f.check_id == "4.5"], [])


class Test18LibraryTestFiles(unittest.TestCase):
    """Tests for CRITICAL #5: 1.8 should skip library/test files."""

    def _make_skill_with_scripts(self, scripts: dict[str, str]) -> Path:
        tmp = Path(tempfile.mkdtemp())
        skill_dir = tmp / "test-skill"
        skill_dir.mkdir()
        (skill_dir / "SKILL.md").write_text(
            "---\nname: test-skill\ndescription: Use when testing.\n---\n\nUse when testing.\n",
            encoding="utf-8",
        )
        scripts_dir = skill_dir / "scripts"
        scripts_dir.mkdir()
        for name, content in scripts.items():
            (scripts_dir / name).write_text(content, encoding="utf-8")
        return skill_dir

    def test_skips_underscore_prefix_library(self) -> None:
        """_common.sh should not be flagged for missing --help."""
        skill_dir = self._make_skill_with_scripts({
            "_common.sh": "#!/bin/bash\nlog() { echo \"$1\"; }\n",
            "main.sh": "#!/bin/bash\nsource _common.sh\necho --help\n",
        })
        findings = check_1_8(str(skill_dir))
        flagged = [f.message for f in findings if "_common.sh" in f.message]
        self.assertEqual(flagged, [])

    def test_skips_test_file(self) -> None:
        """test_foo.py should not be flagged for missing --help."""
        self.assertTrue(_is_library_or_test_file(Path("test_helper.py")))
        self.assertTrue(_is_library_or_test_file(Path("helper_test.py")))
        self.assertTrue(_is_library_or_test_file(Path("_common.sh")))
        self.assertFalse(_is_library_or_test_file(Path("main.py")))
        self.assertFalse(_is_library_or_test_file(Path("deploy.sh")))


class Test110NonInteractiveFallback(unittest.TestCase):
    """Tests for CRITICAL #6: 1.10 should recognize non-interactive fallbacks."""

    def _make_skill_with_script(self, content: str) -> Path:
        tmp = Path(tempfile.mkdtemp())
        skill_dir = tmp / "test-skill"
        skill_dir.mkdir()
        (skill_dir / "SKILL.md").write_text(
            "---\nname: test-skill\ndescription: Use when testing.\n---\n\nUse when testing.\n",
            encoding="utf-8",
        )
        scripts_dir = skill_dir / "scripts"
        scripts_dir.mkdir()
        (scripts_dir / "run.sh").write_text(content, encoding="utf-8")
        return skill_dir

    def test_flags_plain_read_p(self) -> None:
        """A plain read -p without fallback should be flagged."""
        skill_dir = self._make_skill_with_script("#!/bin/bash\nread -p 'Enter value: ' VAL\n")
        findings = check_1_10(str(skill_dir))
        self.assertTrue(any(f.check_id == "1.10" for f in findings))

    def test_skips_read_p_with_tty_check(self) -> None:
        """read -p guarded by [[ -t 0 ]] should not be flagged."""
        skill_dir = self._make_skill_with_script(
            "#!/bin/bash\nif [[ -t 0 ]]; then\n  read -p 'Enter value: ' VAL\nelse\n  VAL=\"default\"\nfi\n"
        )
        findings = check_1_10(str(skill_dir))
        self.assertEqual([f for f in findings if f.check_id == "1.10"], [])


class Test46SuccessCriteria(unittest.TestCase):
    """Tests for HIGH #7: broader success criteria detection."""

    def test_matches_output_heading(self) -> None:
        body = "## Process\n\nDo things.\n\n## Output\n\nReturn JSON."
        findings = check_4_6(body)
        self.assertEqual(findings, [])

    def test_matches_present_results_heading(self) -> None:
        body = "## Steps\n\n1. Analyze.\n\n## Present Results\n\nShow summary."
        findings = check_4_6(body)
        self.assertEqual(findings, [])

    def test_matches_return_result_heading(self) -> None:
        body = "## Steps\n\n1. Analyze.\n\n### Step 10: Return Result\n\nReturn the PR URL."
        findings = check_4_6(body)
        self.assertEqual(findings, [])

    def test_matches_checklist_heading(self) -> None:
        body = "## Steps\n\n1. Do thing.\n\n## Checklist\n\n- [ ] Verified."
        findings = check_4_6(body)
        self.assertEqual(findings, [])

    def test_matches_summary_heading(self) -> None:
        body = "## Process\n\n1. Review.\n\n## Summary\n\nProvide a summary."
        findings = check_4_6(body)
        self.assertEqual(findings, [])

    def test_flags_no_criteria(self) -> None:
        body = "## Process\n\n1. Read.\n2. Review.\n3. Continue."
        findings = check_4_6(body)
        self.assertTrue(any(f.check_id == "4.6" for f in findings))


class Test24HardcodedPaths(unittest.TestCase):
    """Tests for HIGH #10: detect hardcoded user paths."""

    def test_flags_macos_user_path(self) -> None:
        body = "Config is at /Users/takuya.uchida/projects/myapp/config.json"
        findings = check_2_4(body, tempfile.mkdtemp())
        self.assertTrue(any(f.check_id == "2.4" for f in findings))

    def test_flags_linux_home_path(self) -> None:
        body = "Install to /home/developer/.local/bin"
        findings = check_2_4(body, tempfile.mkdtemp())
        self.assertTrue(any(f.check_id == "2.4" for f in findings))

    def test_passes_generic_paths(self) -> None:
        body = "Config is at $HOME/.config/app/settings.json"
        findings = check_2_4(body, tempfile.mkdtemp())
        self.assertEqual(findings, [])

    def test_passes_tilde_path(self) -> None:
        body = "Config is at ~/.config/app/settings.json"
        findings = check_2_4(body, tempfile.mkdtemp())
        self.assertEqual(findings, [])


class Test31DocumentationExamples(unittest.TestCase):
    """Tests for HIGH #8: 3.1 should not flag documentation blocks."""

    def test_skips_json_code_blocks(self) -> None:
        """JSON code blocks are documentation, not executable."""
        body = "Example config:\n```json\n" + "".join(f'"key{i}": "val{i}",\n' for i in range(8)) + "```"
        findings = check_3_1(body)
        self.assertEqual([f for f in findings if f.check_id == "3.1"], [])

    def test_skips_yaml_code_blocks(self) -> None:
        """YAML code blocks are documentation, not executable."""
        body = "Example manifest:\n```yaml\n" + "".join(f"key{i}: val{i}\n" for i in range(8)) + "```"
        findings = check_3_1(body)
        self.assertEqual([f for f in findings if f.check_id == "3.1"], [])

    def test_skips_template_blocks(self) -> None:
        """Blocks with template indicators should be skipped."""
        lines = ["### Problem statement", "(describe the problem)", "### Key sources",
                 "[link to docs]", "### Expected outcome", "(describe what success looks like)",
                 "- [ ] Step 1 complete", "- [ ] Step 2 complete"]
        body = "Template:\n```\n" + "\n".join(lines) + "\n```"
        findings = check_3_1(body)
        self.assertEqual([f for f in findings if f.check_id == "3.1"], [])

    def test_flags_long_bash_block(self) -> None:
        """Genuinely long executable bash blocks should still be flagged."""
        body = "Run this:\n```bash\n" + "".join(f"echo step{i}\n" for i in range(8)) + "```"
        findings = check_3_1(body)
        self.assertTrue(any(f.check_id == "3.1" for f in findings))


class TestMultiSkillRejection(unittest.TestCase):
    """Uploading an entire .claude/skills folder (multiple SKILL.md files)
    should be rejected with a clear error rather than silently evaluating one."""

    def test_ci_wrapper_uses_real_skill_root_for_identity_and_output_evals(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / "wrapped-skill"
            (skill / "evals/files").mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\nname: wrapped-skill\ndescription: Use when checking fixtures.\n---\n\n## Output\nReturn JSON.\n",
                encoding="utf-8",
            )
            (skill / "evals/files/input.csv").write_text("month,revenue\nJanuary,4\n", encoding="utf-8")
            (skill / "evals/evals.json").write_text(json.dumps({"skill_name": "wrapped-skill", "evals": [
                {"id": 1, "prompt": "Summarize revenue.", "expected_output": "A summary.", "files": ["evals/files/input.csv"]},
            ]}), encoding="utf-8")
            command = [sys.executable, str(MODULE_PATH), str(root), "--ci"]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertIn(result.returncode, (0, 2), result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["skill_name"], "wrapped-skill")
            self.assertEqual(payload["metadata"]["file_count"], 3)
            self.assertEqual(payload["metadata"]["output_evals"]["files"][0], {
                "path": "evals/evals.json", "valid": True, "eval_count": 1, "assertion_count": 0, "input_file_count": 1,
            })
            duplicate = root / "other-skill"
            duplicate.mkdir()
            (duplicate / "SKILL.md").write_text("---\nname: other-skill\ndescription: Use when testing.\n---\nBody.", encoding="utf-8")
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            payload = json.loads(result.stdout)
            self.assertTrue(any("multiple SKILL.md" in item["message"] for item in payload["findings"]["error_findings"]))

    def test_rejects_multiple_skill_dirs(self) -> None:
        root = Path(tempfile.mkdtemp())
        for name in ("skill-a", "skill-b"):
            d = root / name
            d.mkdir()
            (d / "SKILL.md").write_text("---\nname: {}\n---\nBody.\n".format(name))
        findings = skill_eval.evaluate(str(root))
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].severity, "ERROR")
        self.assertIn("multiple SKILL.md", findings[0].message)

    def test_accepts_single_nested_skill(self) -> None:
        root = Path(tempfile.mkdtemp())
        d = root / "my-skill"
        d.mkdir()
        (d / "SKILL.md").write_text(
            "---\nname: my-skill\ndescription: Test skill. Use when testing.\n---\n\n"
            "# Steps\n1. Do something\n"
        )
        findings = skill_eval.evaluate(str(root))
        errors = [f for f in findings if f.check_id == "--"]
        self.assertEqual(errors, [], "single nested skill should not trigger multi-skill error")

    def test_accepts_root_level_skill(self) -> None:
        root = Path(tempfile.mkdtemp())
        (root / "SKILL.md").write_text(
            "---\nname: root-skill\ndescription: Test skill. Use when testing.\n---\n\n"
            "# Steps\n1. Do something\n"
        )
        findings = skill_eval.evaluate(str(root))
        errors = [f for f in findings if f.check_id == "--"]
        self.assertEqual(errors, [], "root-level SKILL.md should not trigger multi-skill error")


if __name__ == "__main__":
    unittest.main()
