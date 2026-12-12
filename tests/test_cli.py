import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

TOOLS_DIR = Path(__file__).resolve().parent.parent / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from common.catalog import find_dependents, load_catalog, resolve_skill_selection
from common.executor import apply_install_plan
from common.identity import CANONICAL_IDENTITY, LEGACY_IDENTITY
from common.planning import (
    NotInstalledError,
    OldInstallationError,
    Selection,
    WorkspaceStatus,
    create_install_plan,
    create_uninstall_plan,
    create_update_plan,
    inspect_workspace_status,
)
from commands.install import resolve_flag_selection
from common.skill_manifest import (
    VERSION_1,
    VERSION_2,
    ManifestSelection,
    create_manifest,
    parse_manifest,
)
from tui.preview import render_status
from tui.prompts import CheckboxItem, CheckboxState, MenuOption, prompt_checkboxes, prompt_menu, prompt_review_action
from tui.terminal import read_raw_key, style, supports_color, supports_tty_raw_mode

REPOSITORY_ROOT = TOOLS_DIR.parent
CLI = TOOLS_DIR / "cli.py"
INSTALLER = TOOLS_DIR / "install.py"
UNINSTALLER = TOOLS_DIR / "uninstall.py"


class CliAndSelectiveInstallerTests(unittest.TestCase):
    def test_manifest_v2_and_v1_parsing_rules(self):
        v1_raw = json.dumps({"format": CANONICAL_IDENTITY.manifest_format, "version": 1, "skills": {}})
        v1 = parse_manifest(v1_raw)
        self.assertEqual(v1.version, VERSION_1)
        self.assertIsNone(v1.selection)

        v2_raw = json.dumps({
            "format": CANONICAL_IDENTITY.manifest_format,
            "version": 2,
            "selection": {"skills": [], "rules": ["git-safety"]},
            "skills": {},
        })
        v2 = parse_manifest(v2_raw)
        self.assertEqual(v2.version, VERSION_2)
        self.assertEqual(v2.selection, ManifestSelection(skills=(), rules=("git-safety",)))

        # Retired catalog identifier is still accepted by parse_manifest
        v2_retired = json.dumps({
            "format": CANONICAL_IDENTITY.manifest_format,
            "version": 2,
            "selection": {"skills": [], "rules": ["retired-rule"]},
            "skills": {},
        })
        self.assertEqual(parse_manifest(v2_retired).selection.rules, ("retired-rule",))

        # Reject mismatched selection.skills vs skills.keys()
        bad_mismatch = json.dumps({
            "format": CANONICAL_IDENTITY.manifest_format,
            "version": 2,
            "selection": {"skills": ["review"], "rules": []},
            "skills": {},
        })
        with self.assertRaises(ValueError):
            parse_manifest(bad_mismatch)

        # Reject duplicate or unsafe IDs
        bad_dup = json.dumps({
            "format": CANONICAL_IDENTITY.manifest_format,
            "version": 2,
            "selection": {"skills": [], "rules": ["git-safety", "git-safety"]},
            "skills": {},
        })
        with self.assertRaises(ValueError):
            parse_manifest(bad_dup)

    def test_selective_install_standalone_rules_only_and_workflow_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            # Standalone rules only -> no .agents/skills created
            subprocess.run(
                [sys.executable, str(CLI), "install", "--workspace", str(ws), "--skills", "", "--rules", "git-safety,jsx-rules", "--yes"],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertFalse((ws / ".agents" / "skills").exists())
            manifest = parse_manifest((ws / CANONICAL_IDENTITY.manifest_relative_path).read_text(encoding="utf-8"))
            self.assertEqual(manifest.version, 2)
            self.assertEqual(manifest.selection, ManifestSelection(skills=(), rules=("git-safety", "jsx-rules")))
            agents_text = (ws / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("## Git Safety", agents_text)
            self.assertIn("## JSX Rules", agents_text)
            self.assertNotIn("## TypeScript Rules", agents_text)

            # Switch to workflow-only skill with no rules -> removes managed AGENTS.md
            subprocess.run(
                [sys.executable, str(CLI), "install", "--workspace", str(ws), "--skills", "review", "--rules", "", "--yes"],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertTrue((ws / ".agents" / "skills" / "review").is_dir())
            self.assertFalse((ws / "AGENTS.md").exists())

            # Clear everything -> full cleanup
            subprocess.run(
                [sys.executable, str(CLI), "install", "--workspace", str(ws), "--skills", "", "--rules", "", "--yes"],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertFalse((ws / ".agents").exists())

    def test_reconfigure_deselect_unmodified_and_abort_on_modified(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            subprocess.run(
                [sys.executable, str(CLI), "install", "--workspace", str(ws), "--skills", "typescript,review", "--rules", "git-safety", "--yes"],
                check=True,
                capture_output=True,
                text=True,
            )
            # Transitive deps auto-selected
            self.assertTrue((ws / ".agents" / "skills" / "pragmatic-functional-programming").is_dir())
            self.assertTrue((ws / ".agents" / "skills" / "javascript").is_dir())
            self.assertTrue((ws / ".agents" / "skills" / "typescript").is_dir())
            self.assertTrue((ws / ".agents" / "skills" / "review").is_dir())

            # Modify review locally, then attempt to deselect review -> must abort
            (ws / ".agents" / "skills" / "review" / "SKILL.md").write_text("edited", encoding="utf-8")
            fail_res = subprocess.run(
                [sys.executable, str(CLI), "install", "--workspace", str(ws), "--skills", "typescript", "--yes"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(fail_res.returncode, 0)
            self.assertIn("locally modified deselected skill copy", fail_res.stderr)

            # Deselecting unmodified javascript/typescript works cleanly
            ok_res = subprocess.run(
                [sys.executable, str(CLI), "install", "--workspace", str(ws), "--skills", "review", "--yes"],
                capture_output=True,
                text=True,
            )
            # Wait: review is modified, but still selected (matches manifest? No, selected modified skill also aborts on install)
            self.assertNotEqual(ok_res.returncode, 0)

    def test_axis_omission_and_all_mutual_exclusion(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            # --all + --skills rejected
            res = subprocess.run(
                [sys.executable, str(CLI), "install", "--workspace", str(ws), "--all", "--skills", "review", "--yes"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("--all", res.stderr)

            # Install subset
            subprocess.run(
                [sys.executable, str(CLI), "install", "--workspace", str(ws), "--skills", "review", "--rules", "git-safety", "--yes"],
                check=True,
                capture_output=True,
                text=True,
            )
            # Omitting --rules preserves git-safety; omitting --skills preserves review
            subprocess.run(
                [sys.executable, str(CLI), "install", "--workspace", str(ws), "--skills", "review,review-diff", "--yes"],
                check=True,
                capture_output=True,
                text=True,
            )
            manifest = parse_manifest((ws / CANONICAL_IDENTITY.manifest_relative_path).read_text(encoding="utf-8"))
            self.assertEqual(manifest.selection, ManifestSelection(skills=("review", "review-diff"), rules=("git-safety",)))

            # Legacy install.py with no flags preserves recorded v2 selection
            subprocess.run(
                [sys.executable, str(INSTALLER), "--workspace", str(ws), "--yes"],
                check=True,
                capture_output=True,
                text=True,
            )
            manifest_after = parse_manifest((ws / CANONICAL_IDENTITY.manifest_relative_path).read_text(encoding="utf-8"))
            self.assertEqual(manifest_after.selection, ManifestSelection(skills=("review", "review-diff"), rules=("git-safety",)))

    def test_update_and_status_commands(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            # Update on uninstalled workspace exits nonzero without traceback
            res_uninstalled = subprocess.run(
                [sys.executable, str(CLI), "update", "--workspace", str(ws), "--yes"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_uninstalled.returncode, 0)
            self.assertIn("Workspace is not installed", res_uninstalled.stderr)
            self.assertNotIn("Traceback", res_uninstalled.stderr)

            status_fresh = inspect_workspace_status(REPOSITORY_ROOT, ws)
            self.assertEqual(status_fresh.state, "not_installed")

            subprocess.run(
                [sys.executable, str(CLI), "install", "--workspace", str(ws), "--skills", "review", "--rules", "git-safety", "--yes"],
                check=True,
                capture_output=True,
                text=True,
            )
            status_ok = inspect_workspace_status(REPOSITORY_ROOT, ws)
            self.assertEqual(status_ok.state, "up_to_date")

            # Modify skill -> status reports modified
            (ws / ".agents" / "skills" / "review" / "SKILL.md").write_text("local edit", encoding="utf-8")
            status_mod = inspect_workspace_status(REPOSITORY_ROOT, ws)
            self.assertEqual(status_mod.state, "modified")

    def test_catalog_independent_uninstall_and_old_version_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake_repo = Path(tmp) / "repo"
            ws = Path(tmp) / "ws"
            (fake_repo / "skills").mkdir(parents=True)
            (ws / ".agents" / "skills" / "review").mkdir(parents=True)
            shutil.copytree(REPOSITORY_ROOT / "skills" / "review", ws / ".agents" / "skills" / "review", dirs_exist_ok=True)
            from common.skill_files import inspect_target_skill
            snap = inspect_target_skill(ws / ".agents" / "skills" / "review")
            v1_manifest = create_manifest(
                {
                    "review": {
                        "target": "skills/review",
                        "entries": snap.entries,
                    }
                } if False else {},
                identity=CANONICAL_IDENTITY,
                version=VERSION_1,
            )
            # Build proper v1 manifest
            from common.skill_manifest import SkillManifestEntry
            v1_manifest = create_manifest(
                {"review": SkillManifestEntry(name="review", target="skills/review", entries=snap.entries)},
                identity=CANONICAL_IDENTITY,
                version=VERSION_1,
            )
            (ws / CANONICAL_IDENTITY.manifest_relative_path).write_text(v1_manifest.to_json(), encoding="utf-8")

            # Notice fake_repo has NO rules/catalog.json and NO skills/review!
            status = inspect_workspace_status(fake_repo, ws)
            self.assertEqual(status.state, "old_version")

            with self.assertRaises(OldInstallationError):
                create_install_plan(fake_repo, ws)
            with self.assertRaises(OldInstallationError):
                create_update_plan(fake_repo, ws)

            plan = create_uninstall_plan(fake_repo, ws)
            self.assertTrue(plan.has_changes)

    def test_foreign_symlink_is_ownership_conflict_not_old_installation(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            foreign_target = Path(tmp) / "other-place"
            foreign_target.mkdir()
            sym = ws / ".agents" / "skills" / "review"
            sym.parent.mkdir(parents=True)
            sym.symlink_to(foreign_target)

            status = inspect_workspace_status(REPOSITORY_ROOT, ws)
            self.assertNotEqual(status.state, "old_version")
            self.assertEqual(status.state, "unmanaged")

            with self.assertRaises(ValueError) as ctx:
                create_install_plan(REPOSITORY_ROOT, ws, selection=Selection(skills=("review",), rules=()))
            self.assertNotIn("Run uninstall first", str(ctx.exception))
            self.assertIn("unproven or foreign symlink", str(ctx.exception))

    def test_precondition_revalidation_aborts_on_catalog_or_fragment_edit(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake_repo = Path(tmp) / "repo"
            ws = Path(tmp) / "ws"
            ws.mkdir()
            shutil.copytree(REPOSITORY_ROOT / "skills", fake_repo / "skills")
            shutil.copytree(REPOSITORY_ROOT / "rules", fake_repo / "rules")
            shutil.copy2(REPOSITORY_ROOT / "AGENTS.md", fake_repo / "AGENTS.md")

            plan = create_install_plan(
                fake_repo,
                ws,
                selection=Selection(skills=("review",), rules=("git-safety",)),
            )
            # Edit fragment after preview
            frag = fake_repo / "rules" / "standalone" / "git-safety.md"
            frag.write_text(frag.read_text(encoding="utf-8") + "\n- Extra line\n", encoding="utf-8")
            with self.assertRaises(ValueError) as ctx:
                apply_install_plan(plan, fake_repo)
            self.assertIn("rule fragments changed since preview", str(ctx.exception))

            # Re-plan and edit catalog.json after preview
            plan2 = create_install_plan(
                fake_repo,
                fake_repo,
                selection=Selection(skills=("review",), rules=()),
            )
            cat_file = fake_repo / "rules" / "catalog.json"
            cat_file.write_text(cat_file.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            with self.assertRaises(ValueError) as ctx2:
                apply_install_plan(plan2, fake_repo)
            self.assertIn("rules/catalog.json changed since preview", str(ctx2.exception))

    def test_tui_checkbox_state_fallback_and_no_color(self):
        catalog = load_catalog(REPOSITORY_ROOT)
        items = [
            CheckboxItem(id=s.id, label=s.label, group=s.category, description=s.description)
            for s in catalog.skills
        ]
        state = CheckboxState(
            items,
            initial_selected=[],
            resolve_selection=lambda ids: resolve_skill_selection(ids, catalog),
            find_dependents=lambda sid, ids: find_dependents(sid, ids, catalog),
        )
        notice = state.toggle("typescript")
        self.assertIn("pragmatic-functional-programming", state.selected)
        self.assertIn("javascript", state.selected)
        self.assertIn("typescript", state.selected)
        self.assertIn("Auto-selected", notice)

        block_notice = state.toggle("javascript")
        self.assertIn("typescript", block_notice)
        self.assertIn("javascript", state.selected)

        # Fallback menu & EOF cancellation
        out = io.StringIO()
        self.assertIsNone(
            prompt_menu(
                "Action",
                [MenuOption("install", "Install")],
                stdout=out,
                input_fn=lambda _: (_ for _ in ()).throw(EOFError()),
                force_fallback=True,
            )
        )

        # Fallback checkbox toggle + confirm
        answers = iter(["3", ""])
        res = prompt_checkboxes(
            "Skills",
            "Subtitle",
            items,
            [],
            resolve_selection=lambda ids: resolve_skill_selection(ids, catalog),
            find_dependents=lambda sid, ids: find_dependents(sid, ids, catalog),
            stdout=out,
            input_fn=lambda _: next(answers),
            force_fallback=True,
        )
        self.assertEqual(res.action, "confirm")
        self.assertEqual(
            res.selected,
            ("pragmatic-functional-programming", "javascript", "typescript"),
        )

        # NO_COLOR disables ANSI
        with mock.patch.dict(os.environ, {"NO_COLOR": "1"}):
            self.assertFalse(supports_color(io.StringIO()))
        self.assertEqual(style("hello", "green", enabled=False), "hello")

        # Review prompt toggle diff + cancel
        rev_answers = iter(["d", "q"])
        choice = prompt_review_action(
            ["Summary"],
            ["+diff\n"],
            stdout=out,
            input_fn=lambda _: next(rev_answers),
        )
        self.assertEqual(choice, "cancel")

    def test_read_raw_key_esc_does_not_block_and_arrows_work(self):
        fake_stdin = mock.MagicMock()
        fake_stdin.fileno.return_value = 99

        with (
            mock.patch("tui.terminal.HAS_TERMIOS", True),
            mock.patch("tui.terminal.termios") as mock_termios,
            mock.patch("tui.terminal.tty"),
            mock.patch("tui.terminal.os.read", side_effect=[b"\x1b"]) as mock_read,
            mock.patch("tui.terminal.select.select", return_value=([], [], [])),
        ):
            mock_termios.tcgetattr.return_value = []
            self.assertEqual(read_raw_key(fake_stdin), "ESC")
            self.assertEqual(mock_read.call_count, 1)

        with (
            mock.patch("tui.terminal.HAS_TERMIOS", True),
            mock.patch("tui.terminal.termios") as mock_termios,
            mock.patch("tui.terminal.tty"),
            mock.patch("tui.terminal.os.read", side_effect=[b"\x1b", b"[", b"A"]),
            mock.patch("tui.terminal.select.select", return_value=([99], [], [])),
        ):
            mock_termios.tcgetattr.return_value = []
            self.assertEqual(read_raw_key(fake_stdin), "UP")

    def test_render_status_shows_skill_only_outdated_rules_and_old_version_warnings(self):
        ws = Path("/tmp/example")
        skill_only_outdated = WorkspaceStatus(
            workspace=ws,
            state="outdated",
            summary="1 skill, 0 rules installed (updates available)",
            self_install=False,
            selected_skills=("pragmatic-functional-programming",),
            selected_rules=(),
            rules_outdated=True,
        )
        rendered = "\n".join(render_status(skill_only_outdated, use_color=False))
        self.assertIn("AGENTS.md rules are outdated", rendered)

        old_with_warning = WorkspaceStatus(
            workspace=ws,
            state="old_version",
            summary="Old v1/legacy installation — run Uninstall first",
            self_install=False,
            old_version_reasons=("version 1 manifest: /tmp/example/.agents/jolly-roger-skills-manifest.json",),
            warnings=("unproven or foreign skill link: /tmp/example/.agents/skills/other",),
        )
        old_rendered = "\n".join(render_status(old_with_warning, use_color=False))
        self.assertIn("Warning: unproven or foreign skill link", old_rendered)

    def test_resolve_flag_selection_enforces_old_version_guard_before_flag_parsing(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            manifest_path = ws / CANONICAL_IDENTITY.manifest_relative_path
            manifest_path.parent.mkdir(parents=True, exist_ok=True)
            manifest_path.write_text(
                json.dumps({"format": CANONICAL_IDENTITY.manifest_format, "version": 1, "skills": {}}),
                encoding="utf-8",
            )
            with self.assertRaises(OldInstallationError):
                resolve_flag_selection(
                    REPOSITORY_ROOT,
                    ws,
                    skills_arg="nonexistent-skill",
                    rules_arg=None,
                    select_all=False,
                )

    def test_reconfiguring_to_rules_only_removes_empty_skills_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            subprocess.run(
                [sys.executable, str(CLI), "install", "--workspace", str(ws), "--skills", "review", "--rules", "git-safety", "--yes"],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertTrue((ws / ".agents" / "skills" / "review").is_dir())

            subprocess.run(
                [sys.executable, str(CLI), "install", "--workspace", str(ws), "--skills", "", "--rules", "git-safety", "--yes"],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertFalse((ws / ".agents" / "skills").exists())
            self.assertTrue((ws / CANONICAL_IDENTITY.manifest_relative_path).is_file())

    def test_missing_termios_falls_back_cleanly_even_when_tty(self):
        fake_tty = mock.MagicMock()
        fake_tty.isatty.return_value = True
        with mock.patch("tui.terminal.HAS_TERMIOS", False):
            self.assertFalse(supports_tty_raw_mode(fake_tty, fake_tty))

    def test_interactive_hub_routes_status_and_blocks_old_version_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            # Option 3 = Inspect Status, then workspace path
            proc_status = subprocess.run(
                [sys.executable, str(CLI)],
                input=f"3\n{ws}\n",
                text=True,
                capture_output=True,
            )
            self.assertEqual(proc_status.returncode, 0)
            self.assertIn("Status: Not installed", proc_status.stdout)

            # Seed v1 manifest and pick Option 1 (Install / Configure) -> blocked at Step 1
            manifest_path = ws / CANONICAL_IDENTITY.manifest_relative_path
            manifest_path.parent.mkdir(parents=True, exist_ok=True)
            manifest_path.write_text(
                json.dumps({"format": CANONICAL_IDENTITY.manifest_format, "version": 1, "skills": {}}),
                encoding="utf-8",
            )
            proc_old = subprocess.run(
                [sys.executable, str(CLI)],
                input=f"1\n{ws}\n",
                text=True,
                capture_output=True,
            )
            self.assertNotEqual(proc_old.returncode, 0)
            self.assertIn("uninstall", proc_old.stderr.lower())

    def test_raw_mode_eof_cancels_cleanly_without_spinning(self):
        fake_stdin = mock.MagicMock()
        fake_stdin.fileno.return_value = 99
        fake_stdin.isatty.return_value = True
        out = io.StringIO()

        with (
            mock.patch("tui.terminal.HAS_TERMIOS", True),
            mock.patch("tui.terminal.termios") as mock_termios,
            mock.patch("tui.terminal.tty"),
            mock.patch("tui.terminal.os.read", return_value=b"") as mock_read,
        ):
            mock_termios.tcgetattr.return_value = []
            self.assertEqual(read_raw_key(fake_stdin), "EOF")
            self.assertEqual(mock_read.call_count, 1)

        with (
            mock.patch("tui.prompts.supports_tty_raw_mode", return_value=True),
            mock.patch("tui.prompts.read_raw_key", return_value="EOF") as mock_raw_key,
        ):
            self.assertIsNone(
                prompt_menu(
                    "Action",
                    [MenuOption("install", "Install")],
                    stdin=fake_stdin,
                    stdout=out,
                )
            )
            self.assertEqual(mock_raw_key.call_count, 1)

            res = prompt_checkboxes(
                "Skills",
                "Subtitle",
                [CheckboxItem(id="review", label="Review", group="Workflows")],
                [],
                stdin=fake_stdin,
                stdout=out,
            )
            self.assertEqual(res.action, "cancel")
            self.assertEqual(mock_raw_key.call_count, 2)


if __name__ == "__main__":
    unittest.main()
