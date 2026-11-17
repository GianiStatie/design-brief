"""The whole loop on a throwaway project: set up, record, check, learn, upgrade."""
from __future__ import annotations

import contextlib
import datetime
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from designbrief import check, cli, context, install, learn, records  # noqa: E402
from designbrief.project import DesignBriefError, Project, available_packs  # noqa: E402

NOW = datetime.datetime(2026, 11, 2, 9, 30)


def run(argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = cli.main(argv)
    return code, out.getvalue()


class ProjectCase(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.base)
        self.root = self.base / "speedwagon-foundation"
        self.root.mkdir()
        self.project, self.started, _ = install.init(self.root, ["web"], today="2026-11-01")


class InitTest(ProjectCase):
    def test_init_writes_settings_starters_and_kernel_files(self):
        self.assertIn("docs/design/compass.md", self.started)
        self.assertIn("docs/design/screens/index.md", self.started)
        for rel in (
            ".design-brief/method/process.md",
            ".design-brief/packs/web.md",
            ".claude/skills/ui-design/SKILL.md",
            ".claude/skills/design-reference/SKILL.md",
        ):
            self.assertTrue((self.root / rel).exists(), rel)
        self.assertFalse((self.root / ".design-brief/packs/godot.md").exists())
        self.assertEqual(check.check_project(self.project), [])

    def test_starters_link_each_other_from_the_docs_root(self):
        index = (self.root / "docs/design/index.md").read_text()
        self.assertIn("[[design/compass]]", index)
        self.assertIn("[[design/screens/index]]", index)

    def test_init_again_keeps_the_projects_docs_and_adds_a_pack(self):
        compass = self.root / "docs/design/compass.md"
        compass.write_text("# Ours\n")
        project, started, _ = install.init(self.root, ["pixel-art"])
        self.assertEqual(started, [])
        self.assertEqual(compass.read_text(), "# Ours\n")
        self.assertEqual(project.packs, ["web", "pixel-art"])
        self.assertTrue((self.root / ".design-brief/packs/pixel-art.md").exists())

    def test_an_unknown_pack_is_refused(self):
        with self.assertRaises(DesignBriefError):
            install.init(self.base / "other", ["stone-mask"])

    def test_a_skill_the_project_already_has_is_left_alone(self):
        other = self.base / "passione"
        mine = other / ".claude/skills/design-reference/SKILL.md"
        mine.parent.mkdir(parents=True)
        mine.write_text("the project's own\n")
        _, _, result = install.init(other, ["web"])
        self.assertEqual(mine.read_text(), "the project's own\n")
        self.assertIn(".claude/skills/design-reference/SKILL.md", result.edited)


class UpgradeTest(ProjectCase):
    def test_a_local_edit_is_reported_and_kept(self):
        target = self.root / ".design-brief/method/process.md"
        target.write_text("edited here\n")
        result = install.sync(self.project)
        self.assertEqual(result.edited, [".design-brief/method/process.md"])
        self.assertEqual(target.read_text(), "edited here\n")
        self.assertTrue(any("edited here" in p for p in check.check_project(self.project)))
        install.sync(self.project, force=True)
        self.assertNotEqual(target.read_text(), "edited here\n")
        self.assertEqual(check.check_project(self.project), [])

    def test_a_deleted_kernel_file_is_behind_until_upgraded(self):
        (self.root / ".design-brief/packs/web.md").unlink()
        code, out = run(["--root", str(self.root), "upgrade", "--check"])
        self.assertEqual(code, 1)
        self.assertIn("added: .design-brief/packs/web.md", out)
        self.assertTrue(any("behind the kernel" in p for p in check.check_project(self.project)))
        self.assertEqual(run(["--root", str(self.root), "upgrade"])[0], 0)
        self.assertEqual(check.check_project(self.project), [])

    def test_a_dropped_pack_leaves_the_project(self):
        self.project.config["packs"] = []
        self.project.save()
        result = install.sync(Project.load(self.root))
        self.assertEqual(result.removed, [".design-brief/packs/web.md"])
        self.assertFalse((self.root / ".design-brief/packs/web.md").exists())


class RecordsTest(ProjectCase):
    def test_a_card_gets_the_next_number_and_an_index_row(self):
        first = records.card(self.project, "Stone Ocean — the disc menu", "discs as tabs", problem="p")
        second = records.card(
            self.project, "Steel Ball Run — the race map", "one path", problem="p",
            seen="first-hand", verdict="adapt",
        )
        self.assertEqual(first, "docs/design/references/ref-001-stone-ocean-discs-as-tabs.md")
        self.assertTrue(second.startswith("docs/design/references/ref-002-"))
        index = self.project.references_index.read_text()
        self.assertIn("[[design/references/ref-001-stone-ocean-discs-as-tabs]]", index)
        self.assertEqual(check.check_project(self.project), [])

    def test_a_second_hand_reference_cannot_be_taken(self):
        with self.assertRaises(DesignBriefError):
            records.card(self.project, "Stone Ocean", "discs", verdict="take")

    def test_check_reads_a_card(self):
        rel = records.card(self.project, "Stone Ocean", "discs", problem="p")
        path = self.root / rel
        text = path.read_text().replace("verdict: parked", "verdict: adapt").replace("## Proof", "## Later")
        path.write_text(text)
        self.project.references_index.write_text("# References\n")
        problems = "\n".join(check.check_project(self.project))
        self.assertIn("cannot be `adapt`", problems)
        self.assertIn("no `## Proof` section", problems)
        self.assertIn("no row in docs/design/references/index.md", problems)

    def test_a_screen_gets_a_spec_and_a_row(self):
        rel = records.screen(self.project, "Stand select", "pick a Stand")
        self.assertEqual(rel, "docs/design/screens/stand-select.md")
        self.assertIn("[[design/screens/stand-select]]", self.project.screens_index.read_text())
        self.assertEqual(check.check_project(self.project), [])
        with self.assertRaises(DesignBriefError):
            records.screen(self.project, "Stand select")

    def test_check_finds_a_spec_off_the_map_and_a_row_with_no_spec(self):
        (self.project.path("screens") / "arrow.md").write_text("# Arrow\n")
        with self.project.screens_index.open("a") as handle:
            handle.write("| Gone | [[design/screens/requiem]] | | |\n")
        problems = "\n".join(check.check_project(self.project))
        self.assertIn("arrow.md: not on the screen map", problems)
        self.assertIn("does not exist: requiem", problems)

    def test_a_remark_writes_the_capture_and_the_row(self):
        out = records.remark(
            self.project, "The timer reads as a button", "rule", quote="that timer looks like a button",
            landed="[[design/rules#Rules]]", now=NOW,
        )
        self.assertIn("C-2026-11-02-01", out)
        capture = (self.root / "docs/meta/capture/2026-11-02.md").read_text()
        self.assertIn('> "that timer looks like a button"', capture)
        self.assertIn("Recorded 2026-11-02 09:30. Tags: ui.", capture)
        log = self.project.path("feedback_log").read_text()
        self.assertIn("| 2026-11-02 | C-2026-11-02-01 | The timer reads as a button | Rule | [[design/rules#Rules]] |", log)
        second = records.remark(self.project, "Again", "one-off", quote="again", landed="`docs/x.md`", now=NOW)
        self.assertIn("C-2026-11-02-02", second)
        self.assertEqual(check.check_project(self.project), [])

    def test_a_ui_capture_with_no_row_fails_and_one_before_the_loop_began_does_not(self):
        folder = self.root / "docs/meta/capture"
        folder.mkdir(parents=True)
        entry = "## C-%s-01 — The bar\n\n> \"too thin\"\n\nRecorded %s 10:00. Tags: ui, process. Summary: x\n"
        (folder / "2026-10-30.md").write_text(entry % ("2026-10-30", "2026-10-30"))
        self.assertEqual(check.check_feedback(self.project), [])
        (folder / "2026-11-03.md").write_text(entry % ("2026-11-03", "2026-11-03"))
        problems = check.check_feedback(self.project)
        self.assertEqual(len(problems), 1)
        self.assertIn("C-2026-11-03-01", problems[0])
        records.remark(self.project, "The bar", "one-off", tag="C-2026-11-03-01")
        self.assertIn("does not say where it landed", check.check_feedback(self.project)[0])

    def test_a_pipe_inside_a_wikilink_does_not_split_the_row(self):
        row = "| 2026-11-02 | C-2026-11-02-01 | x | Rule | [[decisions/D-1|the decision]] |"
        self.assertEqual(records.cells(row)[-1], "[[decisions/D-1|the decision]]")


class SkillTest(ProjectCase):
    def test_a_capture_tag_in_a_skill_fails_and_one_in_an_example_does_not(self):
        skill = self.root / ".claude/skills/stand-ui/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("# Stand UI\n\nFormat:\n\n```markdown\n## C-2026-11-02-01 — title\n```\n")
        self.assertEqual(check.check_skills(self.project), [])
        skill.write_text("# Stand UI\n\nKeep the arrow small (C-2026-11-02-01).\n")
        (problem,) = check.check_skills(self.project)
        self.assertIn(".claude/skills/stand-ui/SKILL.md carries 1 capture tag(s)", problem)


class ContextTest(ProjectCase):
    def test_pillars_lead_and_the_task_ranks_the_rest(self):
        records.screen(self.project, "Stand select", "pick a Stand")
        out = context.context(self.project, "focus on the stand select")
        self.assertIn("docs/design/direction.md", out.split("For this task:")[0])
        self.assertIn("docs/design/screens/stand-select.md", out)
        self.assertIn(".design-brief/", out)


class LearnTest(ProjectCase):
    def setUp(self):
        super().setUp()
        self.home = self.base / "kernel"
        (self.home / "inbox").mkdir(parents=True)

    def test_a_lesson_lands_in_the_inbox_with_no_name_on_it(self):
        out = learn.learn(
            self.project, "A fixed bottom bar hid the last row until the list got bottom padding.",
            "web", today="2026-11-02", home=self.home,
        )
        self.assertIn("inbox", out)
        (path,) = (self.home / "inbox").glob("*.md")
        text = path.read_text()
        self.assertIn("layer: web", text)
        self.assertNotIn("speedwagon", text)
        self.assertIn("web: 1 waiting, from 1 project(s)", learn.inbox(self.home))
        self.assertEqual(check.check_kernel(inbox=self.home / "inbox"), [])

    def test_a_lesson_that_says_where_it_came_from_is_refused(self):
        for lesson in (
            "In Speedwagon Foundation the bottom bar hid the last row of the list.",
            "The bar in web/src/app.css hid the last row of the list until padded.",
            "As C-2026-11-02-01 says, the bar hid the last row of the list.",
            "See https://example.com for why the bar hid the last row of the list.",
        ):
            with self.assertRaises(DesignBriefError, msg=lesson):
                learn.learn(self.project, lesson, "web", home=self.home)
        self.assertEqual(list((self.home / "inbox").glob("*.md")), [])

    def test_private_words_are_refused_too(self):
        self.project.config["private_words"] = ["hamon"]
        with self.assertRaises(DesignBriefError):
            learn.learn(self.project, "The hamon meter hid the last row of the list.", "web", home=self.home)

    def test_without_a_kernel_checkout_it_waits_in_the_project(self):
        import os
        from unittest import mock
        with mock.patch.object(learn, "kernel_home", return_value=None), mock.patch.dict(os.environ, {}, clear=False):
            out = learn.learn(self.project, "A fixed bottom bar hid the last row of the list.", "web")
        self.assertIn(".design-brief/outbox/", out)


class KernelTest(unittest.TestCase):
    def test_the_shipped_kernel_is_consistent(self):
        self.assertEqual(check.check_kernel(), [])
        self.assertGreaterEqual(len(check.principles()), 15)
        self.assertEqual(available_packs(), ["godot", "pixel-art", "web"])

    def test_a_pack_rule_must_name_a_principle_and_not_repeat_it(self):
        package = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, package)
        (package / "method").mkdir()
        (package / "packs").mkdir()
        (package / "method/principles.md").write_text(
            "- **M-01** One current thing. Exactly one item is marked as current, whichever\n  input was used last.\n"
        )
        (package / "packs/stand.md").write_text(
            "- **S-01** (M-01) Exactly one item is marked as current, whichever input was used last.\n"
            "- **S-02** (M-99) Something about arrows that is long enough.\n"
            "- **S-03** No principle named here at all.\n"
            "- **S-04** (platform-only) Fine.\n"
            "- **S-05** (M-01) Track the input used last and draw one highlight.\n"
        )
        problems = "\n".join(check.check_kernel(package))
        self.assertIn("S-01 repeats M-01", problems)
        self.assertIn("S-02: (M-99) is not a principle", problems)
        self.assertIn("names no principle", problems)
        self.assertNotIn("S-04", problems)
        self.assertNotIn("S-05", problems)


class CliTest(ProjectCase):
    def test_check_exits_nonzero_on_a_problem(self):
        self.assertEqual(run(["--root", str(self.root), "check"])[0], 0)
        (self.project.path("screens") / "arrow.md").write_text("# Arrow\n")
        code, out = run(["--root", str(self.root), "check"])
        self.assertEqual(code, 1)
        self.assertIn("1 problem(s)", out)

    def test_a_folder_not_set_up_says_so(self):
        code, out = run(["--root", str(self.base), "check"])
        self.assertEqual(code, 2)
        self.assertIn("design-brief init", out)

    def test_settings_survive_a_round_trip(self):
        config = json.loads((self.root / ".design-brief/config.json").read_text())
        self.assertEqual(config["packs"], ["web"])
        self.assertEqual(config["paths"]["capture"], "docs/meta/capture")


@unittest.skipUnless(__import__("importlib").util.find_spec("mcp"), "needs design-brief[mcp]")
class ServeTest(ProjectCase):
    def test_the_server_builds_with_every_tool(self):
        import asyncio
        from designbrief import serve
        server = serve.build_server(self.root)
        tools = asyncio.run(server.list_tools())
        names = {tool.name for tool in tools}
        self.assertEqual(names, {
            "design_context", "design_check", "design_remark", "design_card",
            "design_screen", "design_learn", "design_upgrade_check",
        })


if __name__ == "__main__":
    unittest.main()
