import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOLS_DIR = Path(__file__).resolve().parent.parent / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from common.identity import CANONICAL_IDENTITY, LEGACY_IDENTITY
from common.skill_manifest import parse_manifest

INSTALLER = TOOLS_DIR / "install.py"
REPOSITORY_ROOT = TOOLS_DIR.parent


def _write_minimal_catalog(repo_path: Path, skill_id: str) -> None:
    rules_dir = repo_path / "rules"
    (rules_dir / "skills").mkdir(parents=True, exist_ok=True)
    (rules_dir / "standalone").mkdir(parents=True, exist_ok=True)
    (rules_dir / "catalog.json").write_text(
        json.dumps(
            {
                "version": 1,
                "skills": [
                    {
                        "id": skill_id,
                        "label": skill_id.title(),
                        "category": "workflow",
                        "description": f"{skill_id} skill",
                        "requires": [],
                        "rule_file": None,
                    }
                ],
                "standalone_rules": [],
            }
        ),
        encoding="utf-8",
    )


class InstallerTests(unittest.TestCase):
    def test_install_copies_skills_and_creates_canonical_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "AGENTS.md"
            target.write_text("# Project rules\n\nKeep this rule.\n", encoding="utf-8")
            command = [sys.executable, str(INSTALLER), "--workspace", directory, "--yes"]

            first = subprocess.run(command, capture_output=True, text=True, check=True)
            installed = target.read_text(encoding="utf-8")
            manifest_file = Path(directory) / CANONICAL_IDENTITY.manifest_relative_path

            self.assertIn("Installed skills", first.stdout)
            self.assertIn("# Project rules\n\nKeep this rule.", installed)
            self.assertIn(CANONICAL_IDENTITY.begin_marker, installed)
            self.assertIn("## JavaScript Rules", installed)
            self.assertIn("## Implementation Planning", installed)
            self.assertIn(
                "load and apply `pragmatic-functional-programming` first, `javascript` second, and `typescript` third",
                installed,
            )
            self.assertNotIn("agent-toolkit", installed)
            self.assertTrue(manifest_file.is_file())

            # Verify manifest content
            manifest = parse_manifest(manifest_file.read_text(encoding="utf-8"))
            self.assertEqual(manifest.format, CANONICAL_IDENTITY.manifest_format)

            for name in (
                "review", "review-diff", "merge-master", "implementation-plan",
                "pragmatic-functional-programming", "javascript", "typescript",
            ):
                skill_dir = Path(directory) / ".agents" / "skills" / name
                self.assertTrue(skill_dir.is_dir())
                self.assertFalse(skill_dir.is_symlink())
                self.assertTrue((skill_dir / "SKILL.md").is_file())
                self.assertIn(name, manifest.skills)

            # Verify javascript skill details, excluded files, and internal relative links
            js_dir = Path(directory) / ".agents" / "skills" / "javascript"
            expected_js_refs = {
                "async-and-lifecycle.md",
                "functions-and-errors.md",
                "modules-and-boundaries.md",
                "objects-and-collections.md",
                "values-and-validation.md",
                "verification-and-contracts.md",
            }
            actual_js_refs = {p.name for p in (js_dir / "references").iterdir()}
            self.assertEqual(actual_js_refs, expected_js_refs)
            for ref_name in expected_js_refs:
                ref_path = js_dir / "references" / ref_name
                self.assertTrue(ref_path.is_file())
                self.assertFalse(ref_path.is_symlink())
            self.assertFalse((js_dir / "AGENTS.example.md").exists())

            resolved_js_dir = js_dir.resolve()
            for md_file in js_dir.rglob("*.md"):
                content = md_file.read_text(encoding="utf-8")
                for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", content):
                    if link.startswith("#") or link.startswith("http://") or link.startswith("https://"):
                        continue
                    rel_target = link.split("#")[0]
                    if not rel_target:
                        continue
                    target_file = (md_file.parent / rel_target).resolve()
                    self.assertTrue(
                        target_file.is_file(),
                        f"Broken relative link '{link}' in {md_file.relative_to(js_dir)}",
                    )
                    self.assertTrue(
                        target_file.is_relative_to(resolved_js_dir),
                        f"Link '{link}' in {md_file.relative_to(js_dir)} resolves outside installed skill tree: {target_file}",
                    )

            js_manifest_paths = {entry.path for entry in manifest.skills["javascript"].entries}
            self.assertIn("SKILL.md", js_manifest_paths)
            self.assertIn("references", js_manifest_paths)
            for ref in expected_js_refs:
                self.assertIn(f"references/{ref}", js_manifest_paths)
            self.assertNotIn("AGENTS.example.md", js_manifest_paths)

            # Verify typescript skill details and excluded files
            ts_dir = Path(directory) / ".agents" / "skills" / "typescript"
            ts_skill_md = (ts_dir / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(
                "Requires\n  the pragmatic-functional-programming and javascript skills as foundations",
                ts_skill_md,
            )
            self.assertIn("## Prerequisite and precedence", ts_skill_md)
            prereq_section = ts_skill_md.split("## Prerequisite and precedence", 1)[1].split("\n## ", 1)[0]
            self.assertIn(
                "load and apply `pragmatic-functional-programming` first (general engineering decisions) "
                "and `javascript` second (canonical ECMAScript runtime semantics and mechanisms) "
                "before applying `typescript`",
                prereq_section,
            )
            pfp_idx = prereq_section.index("`pragmatic-functional-programming`")
            js_idx = prereq_section.index("`javascript`")
            ts_idx = prereq_section.index("`typescript`")
            self.assertLess(pfp_idx, js_idx)
            self.assertLess(js_idx, ts_idx)
            expected_ts_refs = {
                "async.md",
                "data-modeling.md",
                "functions.md",
                "modules.md",
                "tooling.md",
                "type-design.md",
                "type-safety.md",
            }
            actual_ts_refs = {p.name for p in (ts_dir / "references").iterdir()}
            self.assertEqual(actual_ts_refs, expected_ts_refs)
            for ref_name in expected_ts_refs:
                ref_path = ts_dir / "references" / ref_name
                self.assertTrue(ref_path.is_file())
                self.assertFalse(ref_path.is_symlink())
            self.assertFalse((ts_dir / "references" / "patterns.md").exists())
            self.assertFalse((ts_dir / "README.md").exists())
            self.assertFalse((ts_dir / "integrations").exists())

            # Verify every relative Markdown link in the installed TypeScript skill resolves within the skill tree
            resolved_ts_dir = ts_dir.resolve()
            for md_file in ts_dir.rglob("*.md"):
                content = md_file.read_text(encoding="utf-8")
                for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", content):
                    if link.startswith("#") or link.startswith("http://") or link.startswith("https://"):
                        continue
                    rel_target = link.split("#")[0]
                    if not rel_target:
                        continue
                    target_file = (md_file.parent / rel_target).resolve()
                    self.assertTrue(
                        target_file.is_file(),
                        f"Broken relative link '{link}' in {md_file.relative_to(ts_dir)}",
                    )
                    self.assertTrue(
                        target_file.is_relative_to(resolved_ts_dir),
                        f"Link '{link}' in {md_file.relative_to(ts_dir)} resolves outside installed skill tree: {target_file}",
                    )

            # Verify typescript entries in manifest
            ts_manifest_paths = {entry.path for entry in manifest.skills["typescript"].entries}
            self.assertIn("SKILL.md", ts_manifest_paths)
            self.assertIn("references", ts_manifest_paths)
            for ref in expected_ts_refs:
                self.assertIn(f"references/{ref}", ts_manifest_paths)
            self.assertNotIn("references/patterns.md", ts_manifest_paths)
            self.assertNotIn("README.md", ts_manifest_paths)
            self.assertNotIn("integrations", ts_manifest_paths)

            # Verify implementation-plan skill details, excluded files, and internal relative links
            plan_dir = Path(directory) / ".agents" / "skills" / "implementation-plan"
            expected_plan_refs = {
                "acceptance-and-verification.md",
                "discovery-and-evidence.md",
                "implementation-detail.md",
                "plan-lifecycle.md",
                "rollout-and-coordination.md",
                "scope-and-boundaries.md",
                "template-and-sections.md",
            }
            actual_plan_refs = {p.name for p in (plan_dir / "references").iterdir()}
            self.assertEqual(actual_plan_refs, expected_plan_refs)
            for ref_name in expected_plan_refs:
                ref_path = plan_dir / "references" / ref_name
                self.assertTrue(ref_path.is_file())
                self.assertFalse(ref_path.is_symlink())
            plan_template = plan_dir / "templates" / "plan.md"
            self.assertTrue(plan_template.is_file())
            self.assertFalse(plan_template.is_symlink())
            self.assertFalse((plan_dir / "AGENTS.example.md").exists())

            resolved_plan_dir = plan_dir.resolve()
            for md_file in plan_dir.rglob("*.md"):
                content = md_file.read_text(encoding="utf-8")
                for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", content):
                    if link.startswith("#") or link.startswith("http://") or link.startswith("https://"):
                        continue
                    rel_target = link.split("#")[0]
                    if not rel_target:
                        continue
                    target_file = (md_file.parent / rel_target).resolve()
                    self.assertTrue(
                        target_file.is_file(),
                        f"Broken relative link '{link}' in {md_file.relative_to(plan_dir)}",
                    )
                    self.assertTrue(
                        target_file.is_relative_to(resolved_plan_dir),
                        f"Link '{link}' in {md_file.relative_to(plan_dir)} resolves outside installed skill tree: {target_file}",
                    )

            plan_manifest_paths = {entry.path for entry in manifest.skills["implementation-plan"].entries}
            self.assertIn("SKILL.md", plan_manifest_paths)
            self.assertIn("references", plan_manifest_paths)
            for ref in expected_plan_refs:
                self.assertIn(f"references/{ref}", plan_manifest_paths)
            self.assertIn("templates", plan_manifest_paths)
            self.assertIn("templates/plan.md", plan_manifest_paths)
            self.assertNotIn("AGENTS.example.md", plan_manifest_paths)

            # Test repeatability
            second = subprocess.run(command, capture_output=True, text=True, check=True)
            self.assertEqual(installed, target.read_text(encoding="utf-8"))
            self.assertIn("Already up to date", second.stdout)

    def test_selective_install_omitting_implementation_plan(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            command = [
                sys.executable,
                str(INSTALLER),
                "--workspace",
                directory,
                "--skills",
                "review",
                "--rules",
                "git-safety",
                "--yes",
            ]
            subprocess.run(command, capture_output=True, text=True, check=True)

            agents_text = (workspace / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("## Git Safety", agents_text)
            self.assertNotIn("## Implementation Planning", agents_text)

            self.assertTrue((workspace / ".agents" / "skills" / "review" / "SKILL.md").is_file())
            self.assertFalse((workspace / ".agents" / "skills" / "implementation-plan").exists())

            manifest_file = workspace / CANONICAL_IDENTITY.manifest_relative_path
            manifest = parse_manifest(manifest_file.read_text(encoding="utf-8"))
            self.assertIn("review", manifest.skills)
            self.assertNotIn("implementation-plan", manifest.skills)

    def test_legacy_workspace_requires_uninstall_first(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            target = workspace / "AGENTS.md"
            legacy_agents = (
                f"# My project\n\n{LEGACY_IDENTITY.begin_marker}\nOld rules\n{LEGACY_IDENTITY.end_marker}\n"
            )
            target.write_text(legacy_agents, encoding="utf-8")
            agents_dir = workspace / ".agents"
            agents_dir.mkdir()
            skills_dir = agents_dir / "skills"
            skills_dir.mkdir()

            review_dir = skills_dir / "review"
            shutil.copytree(REPOSITORY_ROOT / "skills" / "review", review_dir)

            from common.skill_files import inspect_target_skill
            snap = inspect_target_skill(review_dir)
            legacy_manifest_file = workspace / LEGACY_IDENTITY.manifest_relative_path
            legacy_data = {
                "format": LEGACY_IDENTITY.manifest_format,
                "version": 1,
                "skills": {
                    "review": {
                        "target": "skills/review",
                        "entries": [e.to_dict() for e in snap.entries],
                    }
                },
            }
            legacy_manifest_raw = json.dumps(legacy_data)
            legacy_manifest_file.write_text(legacy_manifest_raw, encoding="utf-8")

            command = [sys.executable, str(INSTALLER), "--workspace", str(workspace), "--yes"]
            res = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("uninstall", res.stderr.lower())

            # Legacy files must remain untouched
            self.assertTrue(legacy_manifest_file.exists())
            self.assertEqual(legacy_manifest_file.read_text(encoding="utf-8"), legacy_manifest_raw)
            self.assertFalse((workspace / CANONICAL_IDENTITY.manifest_relative_path).exists())
            self.assertEqual(target.read_text(encoding="utf-8"), legacy_agents)

    def test_update_exact_managed_copy_when_source_changes(self):
        with tempfile.TemporaryDirectory() as fake_repo:
            src_skills = Path(fake_repo) / "skills"
            test_skill = src_skills / "test-skill"
            test_skill.mkdir(parents=True)
            (test_skill / "SKILL.md").write_text("version 1", encoding="utf-8")
            (Path(fake_repo) / "AGENTS.md").write_text("Shared rules", encoding="utf-8")
            shutil.copytree(TOOLS_DIR, Path(fake_repo) / "tools")
            _write_minimal_catalog(Path(fake_repo), "dummy")
            _write_minimal_catalog(Path(fake_repo), "test-skill")

            installer_script = Path(fake_repo) / "tools" / "install.py"

            with tempfile.TemporaryDirectory() as workspace:
                cmd = [sys.executable, str(installer_script), "--workspace", workspace, "--yes"]
                subprocess.run(cmd, check=True, capture_output=True, text=True)

                installed_skill_md = Path(workspace) / ".agents" / "skills" / "test-skill" / "SKILL.md"
                self.assertEqual(installed_skill_md.read_text(encoding="utf-8"), "version 1")

                (test_skill / "SKILL.md").write_text("version 2", encoding="utf-8")

                res = subprocess.run(cmd, check=True, capture_output=True, text=True)
                self.assertIn("Installed skills", res.stdout)
                self.assertEqual(installed_skill_md.read_text(encoding="utf-8"), "version 2")

    def test_refuse_to_overwrite_modified_managed_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            cmd = [sys.executable, str(INSTALLER), "--workspace", directory, "--yes"]
            subprocess.run(cmd, check=True, capture_output=True, text=True)

            review_md = Path(directory) / ".agents" / "skills" / "review" / "SKILL.md"
            review_md.write_text("local modification", encoding="utf-8")

            res = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("locally modified managed skill copy", res.stderr)

    def test_refuse_unmanaged_skill_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            unmanaged = Path(directory) / ".agents" / "skills" / "review"
            unmanaged.mkdir(parents=True)
            (unmanaged / "SKILL.md").write_text("my own review", encoding="utf-8")

            cmd = [sys.executable, str(INSTALLER), "--workspace", directory, "--yes"]
            res = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("unmanaged skill directory", res.stderr)

    def test_proven_current_checkout_legacy_link_requires_uninstall_first(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace_dir = Path(directory).resolve()
            legacy_link = workspace_dir / ".agents" / "skills" / "review"
            legacy_link.parent.mkdir(parents=True)
            target = (REPOSITORY_ROOT / "skills" / "review").resolve()
            legacy_link.symlink_to(os.path.relpath(target, legacy_link.parent))

            cmd = [sys.executable, str(INSTALLER), "--workspace", str(workspace_dir), "--yes"]
            res = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("uninstall", res.stderr.lower())
            self.assertTrue(legacy_link.is_symlink())

    def test_dry_run_makes_no_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            cmd = [sys.executable, str(INSTALLER), "--workspace", directory, "--dry-run"]
            res = subprocess.run(cmd, check=True, capture_output=True, text=True)
            self.assertFalse((Path(directory) / ".agents").exists())
            self.assertFalse((Path(directory) / "AGENTS.md").exists())

    def test_self_install_leaves_agents_md_unchanged(self):
        with tempfile.TemporaryDirectory() as fake_repo:
            (Path(fake_repo) / "AGENTS.md").write_text("Authoritative rules", encoding="utf-8")
            src_skills = Path(fake_repo) / "skills"
            (src_skills / "dummy").mkdir(parents=True)
            (src_skills / "dummy" / "SKILL.md").write_text("data", encoding="utf-8")
            shutil.copytree(TOOLS_DIR, Path(fake_repo) / "tools")
            _write_minimal_catalog(Path(fake_repo), "dummy")

            cmd = [sys.executable, str(Path(fake_repo) / "tools" / "install.py"), "--workspace", fake_repo, "--yes"]
            res = subprocess.run(cmd, check=True, capture_output=True, text=True)
            self.assertIn("Installed skills", res.stdout)
            self.assertEqual((Path(fake_repo) / "AGENTS.md").read_text(encoding="utf-8"), "Authoritative rules")
            self.assertTrue((Path(fake_repo) / ".agents" / "skills" / "dummy").is_dir())

    def test_legacy_self_installation_requires_uninstall_first(self):
        with tempfile.TemporaryDirectory() as fake_repo:
            repo_path = Path(fake_repo)
            authoritative_agents = "# Authoritative rules for this repo\n\n- Rule 1\n- Rule 2\n"
            (repo_path / "AGENTS.md").write_text(authoritative_agents, encoding="utf-8")

            src_skills = repo_path / "skills"
            (src_skills / "dummy").mkdir(parents=True)
            (src_skills / "dummy" / "SKILL.md").write_text("dummy skill v1", encoding="utf-8")
            shutil.copytree(TOOLS_DIR, repo_path / "tools")
            _write_minimal_catalog(repo_path, "dummy")

            target_skills = repo_path / ".agents" / "skills"
            (target_skills / "dummy").mkdir(parents=True)
            (target_skills / "dummy" / "SKILL.md").write_text("dummy skill v1", encoding="utf-8")

            from common.skill_files import inspect_target_skill
            snap = inspect_target_skill(target_skills / "dummy")
            legacy_manifest_file = repo_path / LEGACY_IDENTITY.manifest_relative_path
            legacy_manifest_file.write_text(
                json.dumps({
                    "format": LEGACY_IDENTITY.manifest_format,
                    "version": 1,
                    "skills": {
                        "dummy": {
                            "target": "skills/dummy",
                            "entries": [e.to_dict() for e in snap.entries],
                        }
                    },
                }),
                encoding="utf-8",
            )

            installer_script = repo_path / "tools" / "install.py"
            cmd = [sys.executable, str(installer_script), "--workspace", str(repo_path), "--yes"]
            res = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("uninstall", res.stderr.lower())
            self.assertTrue(legacy_manifest_file.exists())
            self.assertFalse((repo_path / CANONICAL_IDENTITY.manifest_relative_path).exists())

    def test_stale_install_plan_aborts_if_agents_modified_after_preview(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            target = workspace / "AGENTS.md"
            target.write_text("# Project\n\nInitial rule.\n", encoding="utf-8")
            from install import create_install_plan, apply_install_plan
            plan = create_install_plan(REPOSITORY_ROOT, workspace)

            target.write_text("# Project\n\nChanged after preview.\n", encoding="utf-8")

            with self.assertRaises(ValueError) as ctx:
                apply_install_plan(plan, REPOSITORY_ROOT)
            self.assertIn("workspace changed since preview", str(ctx.exception))

    def test_reject_dual_marker_workspace(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            target = workspace / "AGENTS.md"
            target.write_text(
                f"{CANONICAL_IDENTITY.begin_marker}\nCanon\n{CANONICAL_IDENTITY.end_marker}\n"
                f"{LEGACY_IDENTITY.begin_marker}\nLegacy\n{LEGACY_IDENTITY.end_marker}\n",
                encoding="utf-8",
            )
            cmd = [sys.executable, str(INSTALLER), "--workspace", str(workspace), "--yes"]
            res = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("both canonical", res.stderr)

    def test_partial_workspace_legacy_markers_canonical_v1_manifest_requires_uninstall_first(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            target = workspace / "AGENTS.md"
            target.write_text(
                f"# Project heading\n\nPreserve this rule.\n\n{LEGACY_IDENTITY.begin_marker}\nOld block\n{LEGACY_IDENTITY.end_marker}\n\n# Project footer\n",
                encoding="utf-8",
            )
            agents_dir = workspace / ".agents"
            agents_dir.mkdir()
            skills_dir = agents_dir / "skills"
            skills_dir.mkdir()

            review_dir = skills_dir / "review"
            shutil.copytree(REPOSITORY_ROOT / "skills" / "review", review_dir)

            from common.skill_files import inspect_target_skill
            snap = inspect_target_skill(review_dir)
            canonical_manifest_file = workspace / CANONICAL_IDENTITY.manifest_relative_path
            canonical_manifest_file.write_text(
                json.dumps({
                    "format": CANONICAL_IDENTITY.manifest_format,
                    "version": 1,
                    "skills": {
                        "review": {
                            "target": "skills/review",
                            "entries": [e.to_dict() for e in snap.entries],
                        }
                    },
                }),
                encoding="utf-8",
            )

            cmd = [sys.executable, str(INSTALLER), "--workspace", str(workspace), "--yes"]
            res = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("uninstall", res.stderr.lower())

    def test_decline_install_leaves_files_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            target = workspace / "AGENTS.md"
            initial_text = "# Project\n\nCustom rule\n"
            target.write_text(initial_text, encoding="utf-8")

            proc = subprocess.run(
                [sys.executable, str(INSTALLER), "--workspace", str(workspace)],
                input="n\n",
                text=True,
                capture_output=True,
            )
            self.assertEqual(proc.returncode, 0)
            self.assertIn("No changes made.", proc.stdout)
            self.assertEqual(target.read_text(encoding="utf-8"), initial_text)

    def test_dry_run_old_version_does_not_mutate_and_instructs_uninstall(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            target = workspace / "AGENTS.md"
            legacy_text = f"# Project\n\n{LEGACY_IDENTITY.begin_marker}\nOld\n{LEGACY_IDENTITY.end_marker}\n"
            target.write_text(legacy_text, encoding="utf-8")

            agents_dir = workspace / ".agents"
            agents_dir.mkdir()
            legacy_manifest_file = workspace / LEGACY_IDENTITY.manifest_relative_path
            legacy_manifest_file.write_text(
                json.dumps({"format": LEGACY_IDENTITY.manifest_format, "version": 1, "skills": {}}),
                encoding="utf-8",
            )

            cmd = [sys.executable, str(INSTALLER), "--workspace", str(workspace), "--dry-run"]
            res = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("uninstall", res.stderr.lower())

            # Assert files unchanged
            self.assertEqual(target.read_text(encoding="utf-8"), legacy_text)
            self.assertTrue(legacy_manifest_file.exists())
            self.assertFalse((workspace / CANONICAL_IDENTITY.manifest_relative_path).exists())

    def test_reject_dual_manifest_workspace(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            agents_dir = workspace / ".agents"
            agents_dir.mkdir()
            (agents_dir / CANONICAL_IDENTITY.manifest_filename).write_text(
                json.dumps({"format": CANONICAL_IDENTITY.manifest_format, "version": 1, "skills": {}}),
                encoding="utf-8",
            )
            (agents_dir / LEGACY_IDENTITY.manifest_filename).write_text(
                json.dumps({"format": LEGACY_IDENTITY.manifest_format, "version": 1, "skills": {}}),
                encoding="utf-8",
            )

            cmd = [sys.executable, str(INSTALLER), "--workspace", str(workspace), "--yes"]
            res = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("both canonical", res.stderr)

    def test_partial_workspace_canonical_markers_legacy_manifest_requires_uninstall_first(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            target = workspace / "AGENTS.md"
            target.write_text(
                f"# Project\n\n{CANONICAL_IDENTITY.begin_marker}\nCanon block\n{CANONICAL_IDENTITY.end_marker}\n",
                encoding="utf-8",
            )
            agents_dir = workspace / ".agents"
            agents_dir.mkdir()
            skills_dir = agents_dir / "skills"
            skills_dir.mkdir()

            review_dir = skills_dir / "review"
            shutil.copytree(REPOSITORY_ROOT / "skills" / "review", review_dir)

            from common.skill_files import inspect_target_skill
            snap = inspect_target_skill(review_dir)
            legacy_manifest_file = workspace / LEGACY_IDENTITY.manifest_relative_path
            legacy_manifest_file.write_text(
                json.dumps({
                    "format": LEGACY_IDENTITY.manifest_format,
                    "version": 1,
                    "skills": {
                        "review": {
                            "target": "skills/review",
                            "entries": [e.to_dict() for e in snap.entries],
                        }
                    },
                }),
                encoding="utf-8",
            )

            cmd = [sys.executable, str(INSTALLER), "--workspace", str(workspace), "--yes"]
            res = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("uninstall", res.stderr.lower())

    def test_stale_install_plan_aborts_if_manifest_modified_after_preview(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            subprocess.run([sys.executable, str(INSTALLER), "--workspace", str(workspace), "--skills", "review", "--yes"], check=True, capture_output=True, text=True)

            from install import create_install_plan, apply_install_plan, Selection
            plan = create_install_plan(REPOSITORY_ROOT, workspace, selection=Selection(skills=("review", "review-diff"), rules=()))

            canonical_manifest_file = workspace / CANONICAL_IDENTITY.manifest_relative_path
            data = json.loads(canonical_manifest_file.read_text(encoding="utf-8"))
            data["selection"]["rules"] = ["git-safety"]
            canonical_manifest_file.write_text(json.dumps(data), encoding="utf-8")

            with self.assertRaises(ValueError) as ctx:
                apply_install_plan(plan, REPOSITORY_ROOT)
            self.assertIn("workspace manifest changed since preview", str(ctx.exception))

    def test_reject_malformed_legacy_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            agents_dir = workspace / ".agents"
            agents_dir.mkdir()
            legacy_manifest_file = workspace / LEGACY_IDENTITY.manifest_relative_path
            legacy_manifest_file.write_text("{invalid json", encoding="utf-8")

            cmd = [sys.executable, str(INSTALLER), "--workspace", str(workspace), "--yes"]
            res = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("JSON", res.stderr)

    def test_rollback_restores_v2_manifest_and_agents_on_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            target = workspace / "AGENTS.md"
            initial_agents_text = "# Project\n\nCustom rule.\n"
            target.write_text(initial_agents_text, encoding="utf-8")

            subprocess.run([sys.executable, str(INSTALLER), "--workspace", str(workspace), "--skills", "review", "--rules", "git-safety", "--yes"], check=True, capture_output=True, text=True)
            before_agents = target.read_text(encoding="utf-8")
            canonical_manifest_file = workspace / CANONICAL_IDENTITY.manifest_relative_path
            before_manifest = canonical_manifest_file.read_text(encoding="utf-8")

            from install import create_install_plan, apply_install_plan, Selection
            import common.executor as executor

            plan = create_install_plan(REPOSITORY_ROOT, workspace, selection=Selection(skills=("review", "review-diff"), rules=("git-safety", "jsx-rules")))

            orig_write_atomically = executor.write_atomically

            failed_once = False

            def faulty_write_atomically(path, content):
                nonlocal failed_once
                if path == plan.canonical_manifest_path and not failed_once:
                    failed_once = True
                    raise IOError("Disk full simulation")
                return orig_write_atomically(path, content)

            executor.write_atomically = faulty_write_atomically
            try:
                with self.assertRaises(RuntimeError) as ctx:
                    apply_install_plan(plan, REPOSITORY_ROOT)
                self.assertIn("installation failed and was rolled back", str(ctx.exception))
            finally:
                executor.write_atomically = orig_write_atomically

            self.assertEqual(target.read_text(encoding="utf-8"), before_agents)
            self.assertEqual(canonical_manifest_file.read_text(encoding="utf-8"), before_manifest)
            self.assertFalse((workspace / ".agents" / "skills" / "review-diff").exists())

    def test_rollback_directory_ownership_preserves_preexisting_dirs(self):
        from install import create_install_plan, apply_install_plan, Selection
        import common.executor as executor

        for pre_state in ("none", "agents_only", "agents_and_skills"):
            with tempfile.TemporaryDirectory() as directory:
                workspace = Path(directory)
                agents_dir = workspace / ".agents"
                skills_dir = agents_dir / "skills"
                if pre_state == "agents_only":
                    agents_dir.mkdir()
                elif pre_state == "agents_and_skills":
                    skills_dir.mkdir(parents=True)

                plan = create_install_plan(
                    REPOSITORY_ROOT,
                    workspace,
                    selection=Selection(skills=("review",), rules=("git-safety",)),
                )

                orig_write_atomically = executor.write_atomically

                def faulty_write_atomically(path, content):
                    if path == plan.canonical_manifest_path:
                        raise IOError("Disk full simulation")
                    return orig_write_atomically(path, content)

                executor.write_atomically = faulty_write_atomically
                try:
                    with self.assertRaises(RuntimeError):
                        apply_install_plan(plan, REPOSITORY_ROOT)
                finally:
                    executor.write_atomically = orig_write_atomically

                if pre_state == "none":
                    self.assertFalse(agents_dir.exists())
                elif pre_state == "agents_only":
                    self.assertTrue(agents_dir.is_dir())
                    self.assertFalse(skills_dir.exists())
                else:
                    self.assertTrue(agents_dir.is_dir())
                    self.assertTrue(skills_dir.is_dir())
                self.assertFalse((workspace / "AGENTS.md").exists())
                self.assertFalse((workspace / CANONICAL_IDENTITY.manifest_relative_path).exists())

    def test_apply_preserves_preexisting_temp_paths_and_cleans_up_on_setup_failure(self):
        from unittest import mock
        from install import create_install_plan, apply_install_plan, Selection
        import common.executor as executor

        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory) / "ws"
            outside = Path(directory) / "outside"
            outside.mkdir()
            (outside / "keep.txt").write_text("outside", encoding="utf-8")

            agents_dir = workspace / ".agents"
            pre_staging = agents_dir / ".staging_tmp"
            pre_staging.mkdir(parents=True)
            (pre_staging / "keep.txt").write_text("preexisting", encoding="utf-8")
            pre_backup_link = agents_dir / ".backup_tmp"
            pre_backup_link.symlink_to(outside)

            plan = create_install_plan(
                REPOSITORY_ROOT,
                workspace,
                selection=Selection(skills=("review",), rules=()),
            )
            apply_install_plan(plan, REPOSITORY_ROOT)

            self.assertEqual((pre_staging / "keep.txt").read_text(encoding="utf-8"), "preexisting")
            self.assertTrue(pre_backup_link.is_symlink())
            self.assertEqual((outside / "keep.txt").read_text(encoding="utf-8"), "outside")
            leftover = [p for p in agents_dir.iterdir() if p.name.startswith((".staging_tmp.", ".backup_tmp."))]
            self.assertEqual(leftover, [])

        # Setup failure (mkdtemp fails after skills_dir creation) cleans up created dirs
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            plan = create_install_plan(
                REPOSITORY_ROOT,
                workspace,
                selection=Selection(skills=("review",), rules=()),
            )
            with mock.patch.object(executor.tempfile, "mkdtemp", side_effect=OSError("no space")):
                with self.assertRaises(RuntimeError) as ctx:
                    apply_install_plan(plan, REPOSITORY_ROOT)
                self.assertIn("installation failed and was rolled back", str(ctx.exception))
            self.assertFalse((workspace / ".agents").exists())

    def test_post_commit_cleanup_failure_is_surfaced_without_claiming_rollback(self):
        from unittest import mock
        from install import create_install_plan, apply_install_plan, Selection
        import install
        import common.executor as executor

        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            plan = create_install_plan(
                REPOSITORY_ROOT,
                workspace,
                selection=Selection(skills=("review",), rules=()),
            )

            orig_rmtree = executor.shutil.rmtree

            def failing_rmtree(path, *args, **kwargs):
                if Path(path).name.startswith(".staging_tmp."):
                    raise PermissionError("busy temp dir")
                return orig_rmtree(path, *args, **kwargs)

            with mock.patch.object(executor.shutil, "rmtree", side_effect=failing_rmtree):
                with self.assertRaises(executor.PostCommitCleanupError) as ctx:
                    apply_install_plan(plan, REPOSITORY_ROOT)
            msg = str(ctx.exception)
            self.assertIn(".staging_tmp.", msg)
            self.assertIn("committed", msg)
            self.assertNotIn("rolled back", msg)
            # Committed state remains intact
            self.assertTrue((workspace / ".agents" / "skills" / "review").is_dir())
            self.assertTrue((workspace / CANONICAL_IDENTITY.manifest_relative_path).is_file())

        # Verify CLI wrapper exits nonzero without clean-success output
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            with (
                mock.patch.object(sys, "argv", ["install.py", "--workspace", str(workspace), "--skills", "review", "--yes"]),
                mock.patch.object(executor.shutil, "rmtree", side_effect=PermissionError("busy")),
                self.assertRaises(SystemExit) as exit_ctx,
            ):
                install.main()
            self.assertNotEqual(exit_ctx.exception.code, 0)

    def test_rollback_temp_cleanup_failure_preserves_original_error_and_paths(self):
        from unittest import mock
        from install import create_install_plan, apply_install_plan, Selection
        import common.executor as executor

        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            plan = create_install_plan(
                REPOSITORY_ROOT,
                workspace,
                selection=Selection(skills=("review",), rules=()),
            )

            orig_rmtree = executor.shutil.rmtree

            def failing_temp_rmtree(path, *args, **kwargs):
                if Path(path).name.startswith((".staging_tmp.", ".backup_tmp.")):
                    raise PermissionError("locked temp")
                return orig_rmtree(path, *args, **kwargs)

            with (
                mock.patch.object(executor, "write_atomically", side_effect=IOError("Disk full simulation")),
                mock.patch.object(executor.shutil, "rmtree", side_effect=failing_temp_rmtree),
            ):
                with self.assertRaises(RuntimeError) as ctx:
                    apply_install_plan(plan, REPOSITORY_ROOT)
            msg = str(ctx.exception)
            self.assertIn("Disk full simulation", msg)
            self.assertIn(".staging_tmp.", msg)
            self.assertIn(".backup_tmp.", msg)
            self.assertNotIn("was rolled back", msg)
            self.assertIn("rollback cleanup incomplete", msg)


if __name__ == "__main__":
    unittest.main()
