import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

TOOLS_DIR = Path(__file__).resolve().parent.parent / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from common.agents_file import compose_agents_markdown
from common.catalog import (
    find_dependents,
    load_catalog,
    order_rule_selection,
    resolve_skill_selection,
)

REPOSITORY_ROOT = TOOLS_DIR.parent


class CatalogAndAgentsCompositionTests(unittest.TestCase):
    def test_load_repository_catalog_and_parity_with_root_agents_md(self):
        catalog = load_catalog(REPOSITORY_ROOT)
        self.assertEqual(catalog.version, 1)
        self.assertEqual(
            catalog.skill_ids,
            (
                "pragmatic-functional-programming",
                "javascript",
                "typescript",
                "review",
                "review-diff",
                "merge-master",
                "implementation-plan",
            ),
        )
        self.assertEqual(
            catalog.rule_ids,
            (
                "git-safety",
                "jira-safety",
                "mongodb-safety",
                "scss-rules",
                "jsx-rules",
                "readme-guidance",
            ),
        )

        composed_all = compose_agents_markdown(
            catalog.skill_ids,
            catalog.rule_ids,
            catalog,
            REPOSITORY_ROOT,
        )
        root_agents = (REPOSITORY_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertEqual(composed_all, root_agents)

    def test_resolve_skill_selection_transitive_closure(self):
        catalog = load_catalog(REPOSITORY_ROOT)
        ordered, required_by = resolve_skill_selection(["typescript", "review"], catalog)
        self.assertEqual(
            ordered,
            ("pragmatic-functional-programming", "javascript", "typescript", "review"),
        )
        self.assertEqual(required_by["pragmatic-functional-programming"], ("javascript", "typescript"))
        self.assertEqual(required_by["javascript"], ("typescript",))
        self.assertEqual(required_by["typescript"], ())
        self.assertEqual(required_by["review"], ())

    def test_find_dependents_identifies_blocking_skills(self):
        catalog = load_catalog(REPOSITORY_ROOT)
        selected = ("pragmatic-functional-programming", "javascript", "typescript")
        self.assertEqual(
            find_dependents("pragmatic-functional-programming", selected, catalog),
            ("javascript", "typescript"),
        )
        self.assertEqual(find_dependents("javascript", selected, catalog), ("typescript",))
        self.assertEqual(find_dependents("typescript", selected, catalog), ())

    def test_compose_agents_markdown_subsets(self):
        catalog = load_catalog(REPOSITORY_ROOT)
        empty = compose_agents_markdown((), (), catalog, REPOSITORY_ROOT)
        self.assertEqual(empty, "")

        workflow_only = compose_agents_markdown(("review", "merge-master"), (), catalog, REPOSITORY_ROOT)
        self.assertEqual(workflow_only, "")

        implementation_plan_only = compose_agents_markdown(("implementation-plan",), (), catalog, REPOSITORY_ROOT)
        self.assertTrue(implementation_plan_only.startswith("# Development Rules\n\n## Implementation Planning\n"))
        self.assertNotIn("## Git Safety", implementation_plan_only)

        rules_only = compose_agents_markdown((), ("git-safety", "jsx-rules"), catalog, REPOSITORY_ROOT)
        self.assertTrue(rules_only.startswith("# Development Rules\n\n## Git Safety\n"))
        self.assertIn("## JSX Rules\n", rules_only)
        self.assertNotIn("## TypeScript Rules", rules_only)

        ordered_rules = order_rule_selection(["jsx-rules", "git-safety", "jsx-rules"], catalog)
        self.assertEqual(ordered_rules, ("git-safety", "jsx-rules"))

    def _make_temp_repo(self, temp_dir: str) -> Path:
        repo = Path(temp_dir)
        (repo / "skills" / "alpha").mkdir(parents=True)
        (repo / "skills" / "alpha" / "SKILL.md").write_text("# alpha\n", encoding="utf-8")
        (repo / "rules" / "skills").mkdir(parents=True)
        (repo / "rules" / "standalone").mkdir(parents=True)
        (repo / "rules" / "skills" / "alpha.md").write_text("## Alpha\n", encoding="utf-8")
        (repo / "rules" / "standalone" / "beta.md").write_text("## Beta\n", encoding="utf-8")
        return repo

    def test_reject_duplicate_ids_unknown_deps_cycles_and_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self._make_temp_repo(tmp)
            catalog_file = repo / "rules" / "catalog.json"

            # Duplicate ID
            catalog_file.write_text(
                json.dumps({
                    "version": 1,
                    "skills": [
                        {"id": "alpha", "label": "A", "category": "engineering", "description": "d", "requires": [], "rule_file": None},
                        {"id": "alpha", "label": "A2", "category": "engineering", "description": "d", "requires": [], "rule_file": None},
                    ],
                    "standalone_rules": [],
                }),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_catalog(repo)

            # Unknown dependency
            catalog_file.write_text(
                json.dumps({
                    "version": 1,
                    "skills": [
                        {"id": "alpha", "label": "A", "category": "engineering", "description": "d", "requires": ["missing"], "rule_file": None},
                    ],
                    "standalone_rules": [],
                }),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_catalog(repo)

            # Cyclic dependency
            (repo / "skills" / "beta").mkdir(parents=True)
            (repo / "skills" / "beta" / "SKILL.md").write_text("# beta\n", encoding="utf-8")
            catalog_file.write_text(
                json.dumps({
                    "version": 1,
                    "skills": [
                        {"id": "alpha", "label": "A", "category": "engineering", "description": "d", "requires": ["beta"], "rule_file": None},
                        {"id": "beta", "label": "B", "category": "language", "description": "d", "requires": ["alpha"], "rule_file": None},
                    ],
                    "standalone_rules": [],
                }),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_catalog(repo)

            # Path traversal in rule_file
            shutil.rmtree(repo / "skills" / "beta")
            catalog_file.write_text(
                json.dumps({
                    "version": 1,
                    "skills": [
                        {"id": "alpha", "label": "A", "category": "engineering", "description": "d", "requires": [], "rule_file": "rules/skills/../standalone/beta.md"},
                    ],
                    "standalone_rules": [],
                }),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_catalog(repo)

    def test_reject_symlinked_fragment_and_skills_parity_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self._make_temp_repo(tmp)
            catalog_file = repo / "rules" / "catalog.json"

            # Symlinked fragment
            sym_frag = repo / "rules" / "standalone" / "sym.md"
            sym_frag.symlink_to(repo / "rules" / "standalone" / "beta.md")
            catalog_file.write_text(
                json.dumps({
                    "version": 1,
                    "skills": [
                        {"id": "alpha", "label": "A", "category": "engineering", "description": "d", "requires": [], "rule_file": None},
                    ],
                    "standalone_rules": [
                        {"id": "beta", "label": "B", "category": "safety", "description": "d", "rule_file": "rules/standalone/sym.md"},
                    ],
                }),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_catalog(repo)

            # Uncataloged skill directory on disk
            sym_frag.unlink()
            (repo / "skills" / "uncataloged").mkdir()
            (repo / "skills" / "uncataloged" / "SKILL.md").write_text("# u\n", encoding="utf-8")
            catalog_file.write_text(
                json.dumps({
                    "version": 1,
                    "skills": [
                        {"id": "alpha", "label": "A", "category": "engineering", "description": "d", "requires": [], "rule_file": None},
                    ],
                    "standalone_rules": [],
                }),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_catalog(repo)


if __name__ == "__main__":
    unittest.main()
