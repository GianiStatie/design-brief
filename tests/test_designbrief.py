"""The whole loop on a throwaway project: set up, record, check, learn, upgrade."""
from __future__ import annotations

import ast
import contextlib
import datetime
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from designbrief import check, cli, context, install, learn, records  # noqa: E402
from designbrief import scan  # noqa: E402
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
    def test_an_older_executable_cannot_write_or_relabel_a_newer_project(self):
        before = {str(p.relative_to(self.root)): p.read_bytes()
                  for p in self.root.rglob('*') if p.is_file()}
        with mock.patch.object(install, '__version__', '0.0.1'):
            for args in (["upgrade"], ["upgrade", "--force"], ["upgrade", "--check"],
                         ["init", "--packs", "godot"]):
                with self.subTest(args=args):
                    code, out = run(["--root", str(self.root), *args])
                    self.assertNotEqual(code, 0)
                    self.assertIn("newer than running kernel", out)
                    after = {str(p.relative_to(self.root)): p.read_bytes()
                             for p in self.root.rglob('*') if p.is_file()}
                    self.assertEqual(after, before)
            problems = '\n'.join(check.check_kernel_files(self.project))
            self.assertIn('newer than running kernel', problems)
            self.assertNotIn('behind', problems)

    def test_both_version_records_protect_against_downgrades(self):
        for name in ('config.json', 'manifest.json'):
            with self.subTest(name=name):
                path = self.root / '.design-brief' / name
                original = path.read_bytes()
                data = json.loads(original)
                data['version'] = '99.0.0'
                path.write_text(json.dumps(data))
                code, out = run(['--root', str(self.root), 'upgrade', '--force'])
                self.assertNotEqual(code, 0)
                self.assertIn('newer than running kernel', out)
                self.assertEqual(json.loads(path.read_text())['version'], '99.0.0')
                path.write_bytes(original)

    def test_upgrade_checks_version_metadata_even_when_bytes_match(self):
        for name in ('config.json', 'manifest.json'):
            path = self.root / '.design-brief' / name
            data = json.loads(path.read_text())
            data['version'] = '0.0.1'
            path.write_text(json.dumps(data))
        code, out = run(['--root', str(self.root), 'upgrade', '--check'])
        self.assertEqual(code, 1)
        self.assertIn('version', out)
        self.assertEqual(run(['--root', str(self.root), 'upgrade'])[0], 0)
        self.assertEqual(check.check_project(Project.load(self.root)), [])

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

    def test_a_deleted_kernel_file_differs_until_upgraded(self):
        (self.root / ".design-brief/packs/web.md").unlink()
        code, out = run(["--root", str(self.root), "upgrade", "--check"])
        self.assertEqual(code, 1)
        self.assertIn("added: .design-brief/packs/web.md", out)
        self.assertTrue(any("differs from running kernel" in p for p in check.check_project(self.project)))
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
        self.assertIn("no States section", out)
        self.assertIn("2 problem(s)", out)

    def test_a_folder_not_set_up_says_so(self):
        code, out = run(["--root", str(self.base), "check"])
        self.assertEqual(code, 2)
        self.assertIn("design-brief init", out)

    def test_settings_survive_a_round_trip(self):
        config = json.loads((self.root / ".design-brief/config.json").read_text())
        self.assertEqual(config["packs"], ["web"])
        self.assertEqual(config["paths"]["capture"], "docs/meta/capture")


class SpecCheckTest(ProjectCase):
    def write_spec(self, body, name="arrow"):
        (self.project.path("screens") / ("%s.md" % name)).write_text(body)
        with self.project.screens_index.open("a") as handle:
            handle.write("| %s | [[design/screens/%s]] | | |\n" % (name.title(), name))
        return self.project

    def test_a_spec_with_no_states_fails(self):
        self.write_spec("# Arrow\n## Purpose\nThe arrow restates what the United States said.\n")
        self.assertIn("no States section", "\n".join(check.check_project(self.project)))

    def test_states_as_a_heading_or_as_a_bold_label_both_pass(self):
        self.write_spec("# Arrow\n## States\nEmpty, loading.\n")
        self.assertEqual(check.check_project(self.project), [])
        again = self.write_spec("# Arrow\n- **States:** first visit, empty, failed.\n", "requiem")
        self.assertEqual(check.check_project(again), [])

    def test_a_record_line_left_empty_fails_and_one_not_done_is_listed(self):
        self.write_spec(
            "# Arrow\n## States\nEmpty.\n## Record\n\n- Difference list:\n"
            "- Before/after pair: not done: the Stand was never rendered\n"
            "- Compass: does not apply: a copy fix\n"
        )
        problems = "\n".join(check.check_project(self.project))
        self.assertIn("Record has nothing for `Difference list`", problems)
        self.assertNotIn("Before/after", problems)
        self.assertNotIn("Compass", problems)
        notes = check.open_records(self.project)
        self.assertEqual(len(notes), 1)
        self.assertIn("Before/after pair", notes[0])

    def test_a_done_screen_needs_the_owner_to_have_used_it(self):
        self.write_spec(
            "# Arrow\n\n**Status:** done\n\n## States\nEmpty.\n## Done when\n- [x] It points\n## Record\n\n"
            "- Owner has used it: not done: Polnareff has not held it yet\n"
        )
        self.assertIn("does not say the owner has used it", "\n".join(check.check_screens(self.project)))
        self.write_spec(
            "# Arrow\n\n**Status:** done\n\n## States\nEmpty.\n## Done when\n- [x] It points\n## Record\n\n"
            "- Owner has used it: 2026-11-02, \"it points true\"\n"
        )
        self.assertEqual(check.check_screens(self.project), [])

    def test_done_requires_nonempty_criteria_in_spec_or_map(self):
        for section in ('', '## Done when\n', '## Done when\nSomeday.\n',
                        '## Done when\n- [x] \n'):
            for location in ('spec', 'map'):
                with self.subTest(section=section, location=location):
                    self.project.screens_index.write_text('# Screens\n')
                    self.write_spec('# Arrow\n' + ('**Status:** done\n' if location == 'spec' else '')
                                    + '## States\nEmpty.\n' + section
                                    + '## Record\n- Owner has used it: 2026-11-02, "it points true"\n')
                    if location == 'map':
                        with self.project.screens_index.open('a') as handle:
                            handle.write('| Arrow | [[design/screens/arrow]] | done |\n')
                    self.assertIn('no nonempty `Done when` criteria',
                                  '\n'.join(check.check_screens(self.project)))

    def test_the_map_and_the_spec_agree_on_a_status(self):
        (self.project.path("screens") / "arrow.md").write_text(
            "# Arrow\n\n**Status:** in work\n\n## States\nEmpty.\n"
        )
        with self.project.screens_index.open("a") as handle:
            handle.write("| Arrow | [[design/screens/arrow]] | point the way | done |\n")
        problems = "\n".join(check.check_screens(self.project))
        self.assertIn("its status is in work, and the screen map says done", problems)
        self.assertIn("does not say the owner has used it", problems)

    def test_a_status_only_on_the_map_is_read_from_there(self):
        self.write_spec("# Arrow\n## States\nEmpty.\n")
        self.assertEqual(check.check_screens(self.project), [])
        with self.project.screens_index.open("a") as handle:
            handle.write("| Arrow | [[design/screens/arrow]] | point the way | done |\n")
        self.assertIn("does not say the owner has used it", "\n".join(check.check_screens(self.project)))

    def test_the_projects_opt_in_sections_are_enforced(self):
        config = self.root / ".design-brief/config.json"
        settings = json.loads(config.read_text())
        settings["spec_sections"] = ["Input"]
        config.write_text(json.dumps(settings))
        self.project = Project.load(self.root)
        self.write_spec("# Arrow\n## States\nEmpty.\n")
        problems = "\n".join(check.check_screens(self.project))
        self.assertIn("no `Input` section", problems)
        self.write_spec("# Arrow\n## States\nEmpty.\n- **Input:** ui_cancel goes back.\n")
        self.assertEqual(check.check_screens(self.project), [])


    def test_a_started_row_needs_a_spec(self):
        with self.project.screens_index.open("a") as handle:
            handle.write("| Proposed | none yet | later | proposed |\n| Arrow | none yet | point the way | in work |\n")
        (problem,) = check.check_screens(self.project)
        self.assertIn("`Arrow` is in work and links no spec", problem)
        self.assertIn('design-brief screen "Arrow"', problem)

    def test_a_done_screen_has_every_done_when_line_ticked(self):
        spec = (
            "# Arrow\n\n**Status:** %s\n\n## States\nEmpty.\n## Done when\n\n- [x] It points at a user\n"
            "- [%s] It gives a Stand\n## Record\n\n- Owner has used it: 2026-11-02, \"it points true\"\n"
        )
        self.write_spec(spec % ("done", " "))
        (problem,) = check.check_screens(self.project)
        self.assertIn('1 `Done when` line(s) are not ticked (first: "It gives a Stand")', problem)
        self.write_spec(spec % ("used", " "))
        self.assertEqual(check.check_screens(self.project), [])
        self.write_spec(spec % ("done", "x"))
        self.assertEqual(check.check_screens(self.project), [])

    def test_a_started_spec_that_does_not_say_when_it_is_done_is_listed(self):
        self.write_spec("# Arrow\n\n**Status:** in work\n\n## States\nEmpty.\n")
        self.assertEqual(check.check_screens(self.project), [])
        (note,) = check.open_specs(self.project)
        self.assertIn("does not say when it is done", note)
        self.write_spec("# Arrow\n\n**Status:** in work\n\n## States\nEmpty.\n## Done when\n- [ ] It points\n")
        self.assertEqual(check.open_specs(self.project), [])
        records.screen(self.project, "Stand select", "pick a Stand")
        self.assertEqual(check.open_specs(self.project), [])


def _row(root, row):
    with (root / "docs/design/screens/index.md").open("a") as handle:
        handle.write(row)


def _spec(root, body, row="| Arrow | [[design/screens/arrow]] | | |\n"):
    (root / "docs/design/screens/arrow.md").write_text(body)
    _row(root, row)


def _capture(root, body):
    folder = root / "docs/meta/capture"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "2026-11-03.md").write_text(body)


USED = "## Record\n\n- Owner has used it: 2026-11-02, \"it points true\"\n"
ENTRY = "## C-2026-11-03-01 — The bar\n\n> \"too thin\"\n\nRecorded 2026-11-03 10:00. Tags: ui. Summary: x\n"

# A sound project broken one way at a time: (the check, what was broken, the breakage, what check says).
BREAKS = [
    ("check_project", "a core doc deleted",
     lambda root: (root / "docs/design/rules.md").unlink(), "is missing (rules in the settings)"),
    ("check_kernel_files", "a kernel file edited",
     lambda root: (root / ".design-brief/method/process.md").write_text("ours now\n"), "was edited here"),
    ("check_kernel_files", "a kernel file deleted",
      lambda root: (root / ".design-brief/packs/web.md").unlink(), "differs from running kernel"),
    ("check_cards", "a card with a field taken out",
     lambda root: [p.write_text(p.read_text().replace("verdict: parked\n", ""))
                   for p in [root / records.card(Project.load(root), "Stone Ocean", "discs", problem="p")]],
     "no `verdict:` in its front matter"),
    ("check_cards", "a card off the index",
     lambda root: [records.card(Project.load(root), "Stone Ocean", "discs", problem="p"),
                   (root / "docs/design/references/index.md").write_text("# References\n")],
     "no row in docs/design/references/index.md"),
    ("check_screens", "a spec off the map",
     lambda root: (root / "docs/design/screens/arrow.md").write_text("# Arrow\n## States\nEmpty.\n"),
     "not on the screen map"),
    ("check_screens", "a spec with no states",
     lambda root: _spec(root, "# Arrow\n"), "no States section"),
    ("check_screens", "a Record line left empty",
     lambda root: _spec(root, "# Arrow\n## States\nEmpty.\n## Record\n\n- Findings:\n"), "Record has nothing for"),
    ("check_screens", "a done the owner has not used",
     lambda root: _spec(root, "# Arrow\n\n**Status:** done\n\n## States\nEmpty.\n"),
     "does not say the owner has used it"),
    ("check_screens", "a done with a line not ticked",
     lambda root: _spec(root, "# Arrow\n\n**Status:** done\n\n## States\nEmpty.\n## Done when\n- [ ] It points\n" + USED),
     "`Done when` line(s) are not ticked"),
    ("check_screens", "the map and the spec disagreeing",
     lambda root: _spec(root, "# Arrow\n\n**Status:** in work\n\n## States\nEmpty.\n",
                        "| Arrow | [[design/screens/arrow]] | | used |\n"),
     "and the screen map says used"),
    ("check_screens", "a started row with no spec",
     lambda root: _row(root, "| Arrow | none yet | | in work |\n"),
     "links no spec"),
    ("check_screens", "a row linking a spec that is gone",
     lambda root: _row(root, "| Gone | [[design/screens/requiem]] | | |\n"),
     "does not exist: requiem"),
    ("check_feedback", "a ui remark with no row",
     lambda root: _capture(root, ENTRY), "is tagged ui and has no row"),
    ("check_feedback", "a row that does not say where it landed",
     lambda root: [_capture(root, ENTRY), records.remark(Project.load(root), "The bar", "one-off", tag="C-2026-11-03-01")],
     "does not say where it landed"),
    ("check_skills", "a capture tag in a skill",
     lambda root: [(root / ".claude/skills/stand-ui").mkdir(parents=True),
                   (root / ".claude/skills/stand-ui/SKILL.md").write_text("Keep it small (C-2026-11-02-01).\n")],
     "capture tag(s)"),
]


class EveryCheckRefusesTest(unittest.TestCase):
    """Each check is seen failing: a sound project, broken on purpose, is refused, and told what to do."""

    def test_a_sound_project_broken_one_way_is_refused(self):
        for _, what, breakage, says in BREAKS:
            with self.subTest(what), tempfile.TemporaryDirectory() as base:
                root = Path(base) / "speedwagon-foundation"
                root.mkdir()
                project, _, _ = install.init(root, ["web"], today="2026-11-01")
                self.assertEqual(check.check_project(project), [])
                breakage(root)
                problems = check.check_project(Project.load(root))
                hits = [problem for problem in problems if says in problem]
                self.assertTrue(hits, "%s passed: %s" % (what, problems))

    def test_every_check_has_a_breakage(self):
        checks = {name for name in vars(check) if name.startswith("check_")} - {"check_kernel"}
        self.assertEqual(checks, {name for name, _, _, _ in BREAKS})

    def test_every_problem_says_what_to_do(self):
        doing = (";", "run `")
        source = Path(check.__file__).read_text(encoding="utf-8")
        for node in ast.walk(ast.parse(source)):
            appended = isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "append"
            if not appended or getattr(node.func.value, "id", "") != "problems":
                continue
            text = "".join(part.value for part in ast.walk(node) if isinstance(part, ast.Constant) and isinstance(part.value, str))
            self.assertTrue(any(mark in text for mark in doing), "line %d names no next step: %s" % (node.lineno, text[:70]))


class ScanTest(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.base)

    def test_the_known_ratios(self):
        white, black = (1.0, 1.0, 1.0), (0.0, 0.0, 0.0)
        self.assertAlmostEqual(scan.contrast(black, white), 21.0, places=2)
        self.assertAlmostEqual(scan.contrast(white, black), 21.0, places=2)
        self.assertAlmostEqual(scan.contrast(scan.parse_color("#767676")[:3], white), 4.54, places=2)
        self.assertAlmostEqual(scan.contrast(scan.parse_color("#777")[:3], white), 4.48, places=2)

    def test_a_color_in_each_css_form(self):
        self.assertEqual(scan.parse_color("#f00"), (1.0, 0.0, 0.0, 1.0))
        self.assertEqual(scan.parse_color("#0aa"), (0.0, 0.6666666666666666, 0.6666666666666666, 1.0))
        self.assertEqual(scan.parse_color("#FF000080")[3], 128 / 255)
        self.assertEqual(scan.parse_color("rgba(0, 0, 0, 0.5)"), (0.0, 0.0, 0.0, 0.5))
        self.assertEqual(scan.parse_color("rgb(255 0 0 / 0.5)"), (1.0, 0.0, 0.0, 0.5))
        self.assertEqual(scan.parse_color("rgb(50% 0% 0%)"), (0.5, 0.0, 0.0, 1.0))
        self.assertIsNone(scan.parse_color("inherit"))

    def test_alpha_sits_on_its_stated_ground(self):
        half_red = scan.over((1.0, 0.0, 0.0, 0.5), (1.0, 1.0, 1.0))
        self.assertEqual(half_red, (1.0, 0.5, 0.5))
        self.assertAlmostEqual(scan.contrast(half_red, (1.0, 1.0, 1.0)), 2.44, places=2)

    def test_large_text_and_bold_meet_a_lower_ratio(self):
        self.assertEqual(scan.text_threshold(14, False), scan.TEXT_RATIO)
        self.assertEqual(scan.text_threshold(24, False), scan.LARGE_RATIO)
        self.assertEqual(scan.text_threshold(19, True), scan.LARGE_RATIO)
        self.assertEqual(scan.text_threshold(19, False), scan.TEXT_RATIO)

    def test_a_name_and_an_hsl_read_like_their_hex(self):
        self.assertEqual(scan.parse_color("white"), (1.0, 1.0, 1.0, 1.0))
        self.assertEqual(scan.parse_color("teal"), scan.parse_color("#008080"))
        self.assertEqual(scan.parse_color("hsl(0 0% 100%)"), (1.0, 1.0, 1.0, 1.0))
        self.assertEqual(scan.parse_color("hsla(120, 100%, 50%, 0.5)"), (0.0, 1.0, 0.0, 0.5))
        self.assertIsNone(scan.parse_color("#1234567"))
        self.assertIsNone(scan.parse_color("oklch(70% 0.1 200)"))

    def css(self, text):
        path = self.base / "stand.css"
        path.write_text(text)
        return scan.css_report(path)

    def test_a_stylesheet_reports_its_pairs(self):
        findings, unchecked = self.css(
            ":root { --ink: #262d33; --paper: #fffdf5; }\n"
            ".sheet { color: var(--ink); background: var(--paper); }\n"
            ".sheet small { color: #999; background: #fff; font-size: 14px; }\n"
            ".sheet .title { color: #eee; background: #000; font-size: 25px; }\n"
            ".sheet .dusk { color: rgba(0, 0, 0, 0.4); background: #fff; }\n"
        )
        self.assertEqual(findings, [
            ".sheet small: #999 on #fff is 2.85:1, needs 4.5",
            ".sheet .dusk: rgba(0, 0, 0, 0.4) on #fff is 2.85:1, needs 4.5",
        ])
        self.assertEqual(unchecked, [])

    def test_the_last_declaration_of_a_property_is_the_one_judged(self):
        self.assertEqual(self.css(".a { color: #999; color: #000; background: #fff; }\n")[0], [])
        self.assertEqual(len(self.css(".a { color: #000; color: #999; background: #fff; }\n")[0]), 1)

    def test_only_a_known_unit_makes_text_large(self):
        for size in ("90%", "2em", "30", "var(--big)"):
            findings, _ = self.css(".a { color: #888; background: #fff; font-size: %s; }\n" % size)
            self.assertIn("needs 4.5", findings[0], size)
        for size in ("24px", "1.5rem", "18pt"):
            self.assertEqual(self.css(".a { color: #888; background: #fff; font-size: %s; }\n" % size)[0], [], size)

    def test_a_variable_set_below_its_use_is_read(self):
        findings, unchecked = self.css(".a { color: var(--late); background: #fff; }\n:root { --late: #ddd; }\n")
        self.assertEqual(findings, [".a: #ddd on #fff is 1.36:1, needs 4.5"])
        self.assertEqual(unchecked, [])

    def test_names_and_gradients_are_grounds_too(self):
        findings, _ = self.css(
            ".a { color: white; background: url(star#fff.png) no-repeat center / cover white; }\n"
            ".b { color: #fff; background: linear-gradient(to right, #000, #eee); }\n"
        )
        self.assertEqual(findings, [
            ".a: white on white is 1.00:1, needs 4.5",
            ".b: #fff on #eee is 1.16:1, needs 4.5",
        ])

    def test_what_cannot_be_read_is_named_not_passed(self):
        findings, unchecked = self.css(
            ".a { color: var(--stand); background: #fff; }\n"
            ".b { color: oklch(70% 0.1 200); background: #fff; }\n"
            ".c { color: #000; background: rgba(255, 255, 255, 0.5); }\n"
            ".d { color: mauve; background: #fff; }\n"
            ".e { color: inherit; background: #fff; }\n"
        )
        self.assertEqual(findings, [])
        self.assertEqual(len(unchecked), 4)
        self.assertIn(".a: var(--stand) on #fff — var(--stand) is not set in this file", unchecked)
        self.assertIn("lets through", unchecked[2])
        code, out = run(["scan", "css", str(self.base / "stand.css")])
        self.assertEqual(code, 0)
        self.assertIn("0 finding(s), 4 not checked", out)

    def typed(self, text):
        path = self.base / "stand.css"
        path.write_text(text)
        return scan.css_technique(path)

    def test_hover_wants_a_mouse(self):
        findings, _ = self.typed(
            ".arrow:hover { color: red; }\n"
            "@media (hover: hover) {\n  .bow:hover { color: red; }\n}\n"
            "@media (hover: hover) and (pointer: fine) {\n  .mask:hover { color: red; }\n}\n"
        )
        self.assertEqual(findings, [
            "line 1: .arrow:hover is outside `@media (hover: hover) and (pointer: fine)` (W-15)",
            "line 3: .bow:hover is outside `@media (hover: hover) and (pointer: fine)` (W-15)",
        ])

    def test_motion_is_opted_into_and_a_fade_is_not_motion(self):
        findings, unchecked = self.typed(
            "@keyframes rush { from { transform: translateX(-8px); } to { transform: none; } }\n"
            "@keyframes fade { from { opacity: 0; } to { opacity: 1; } }\n"
            ".stand { animation: rush 0.2s ease-out; }\n"
            ".ghost { animation: fade 0.2s ease-out; transition: opacity 0.2s, color 0.2s; }\n"
            ".fist { transition: transform 0.1s ease-out; }\n"
            ".far { animation: requiem 1s; }\n"
            "@media (prefers-reduced-motion: no-preference) {\n"
            "  .star { animation: rush 0.2s ease-out; transition: transform 0.1s ease-out; }\n}\n"
            "@media (prefers-reduced-motion: reduce) {\n  .stand { animation: none; }\n}\n"
        )
        self.assertEqual(findings, [
            "line 3: .stand animates transform outside `prefers-reduced-motion: no-preference` (W-06)",
            "line 5: .fist moves transform in a transition outside `prefers-reduced-motion: no-preference` (W-06)",
        ])
        self.assertEqual(unchecked, [
            "line 6: .far runs `animation: requiem 1s`, whose keyframes are not in this file"])

    def test_the_outline_all_ease_in_and_px(self):
        findings, _ = self.typed(
            ".a:focus-visible { outline: none; }\n"
            ".b:focus-visible { outline: 2px solid transparent; }\n"
            ".c:focus:not(:focus-visible) { outline: none; }\n"
            ".d { transition: all 0.2s; }\n"
            ".e { transition: 0.2s ease-out; }\n"
            ".f { transition: opacity 0.2s ease-in; }\n"
            ".g { transition: opacity 0.2s ease-in-out, color var(--quick) var(--ease-out); }\n"
            ".h { font-size: 14px; }\n"
            ".i { font-size: 0.875rem; }\n"
            ".j { font-size: clamp(1rem, 0.8rem + 1vw, 1.5rem); }\n"
        )
        self.assertEqual([finding.split(" (W-")[1] for finding in findings],
                         ["05)", "16)", "16)", "16)", "07)"])
        self.assertIn("line 1: .a:focus-visible has `outline: none`", findings[0])
        self.assertIn("line 5: .e has a transition that names no property", findings[2])
        self.assertIn("line 6: .f eases in", findings[3])
        self.assertIn("line 8: .h sizes text in px (`14px`)", findings[4])

    def test_a_tap_highlight_taken_off_wants_a_press_state(self):
        findings, unchecked = self.typed(
            ".ora, .muda { -webkit-tap-highlight-color: transparent; }\n"
            ".ora:active { opacity: 0.8; }\n"
            "body { -webkit-tap-highlight-color: rgba(0, 0, 0, 0); }\n"
        )
        self.assertEqual(findings, ["line 1: .muda takes the tap highlight off and has no `:active` state (W-15)"])
        self.assertEqual(len(unchecked), 1)
        self.assertIn("line 3: body takes the tap highlight off for the whole page", unchecked[0])

    def test_a_nested_rule_is_read_with_what_it_sits_in(self):
        findings, _ = self.typed(
            ".door {\n  -webkit-tap-highlight-color: transparent;\n"
            "  &:active { opacity: 0.8; }\n  &:hover { color: red; }\n}\n"
        )
        self.assertEqual(findings, [
            "line 4: .door:hover is outside `@media (hover: hover) and (pointer: fine)` (W-15)"])

    def test_a_waiver_needs_its_reason(self):
        self.assertEqual(self.typed(
            "/* design-brief: allow W-07 — a glyph drawn to fill its box */\n.glyph { font-size: 96px; }\n")[0], [])
        self.assertEqual(self.typed(
            ".glyph {\n  /* design-brief: allow W-07: drawn to fill its box */\n  font-size: 96px;\n}\n")[0], [])
        self.assertEqual(len(self.typed("/* design-brief: allow W-07 */\n.glyph { font-size: 96px; }\n")[0]), 1)
        self.assertEqual(len(self.typed(
            "/* design-brief: allow W-05 — drawn to fill its box */\n.glyph { font-size: 96px; }\n")[0]), 1)
        self.assertEqual(len(self.typed(
            "/* design-brief: allow W-07 — drawn to fill its box */\n.glyph { font-size: 96px; }\n"
            ".next { font-size: 14px; }\n")[0]), 1)

    def test_scan_css_says_both_the_pairs_and_the_typing(self):
        path = self.base / "stand.css"
        path.write_text(".card { color: #999; background: #fff; }\n.card:hover { color: #000; }\n")
        code, out = run(["scan", "css", str(path)])
        self.assertEqual(code, 1)
        self.assertIn("2.85:1", out)
        self.assertIn("(W-15)", out)
        self.assertIn("2 finding(s)", out)

    def test_alpha_is_laid_over_the_ground_given(self):
        self.assertTrue(scan.ratio_report("rgba(255, 255, 255, 0.5)", "#808080").startswith("2.16:1"))
        self.assertTrue(scan.ratio_report("rgba(255, 0, 0, 0.5)", "#fff").startswith("2.44:1"))
        with self.assertRaises(DesignBriefError):
            scan.ratio_report("#000", "rgba(255, 255, 255, 0.5)")

    def test_widths_and_targets(self):
        self.assertEqual(scan.parse_widths(""), [375, 390, 1280])
        self.assertEqual(scan.parse_widths("320, 768"), [320, 768])
        for bad in ("wide", "0", ","):
            with self.assertRaises(DesignBriefError):
                scan.parse_widths(bad)
        page = self.base / "stand.html"
        page.write_text("<p>Star Platinum</p>\n")
        self.assertEqual(scan.target_url(str(page)), page.resolve().as_uri())
        self.assertEqual(scan.target_url("stand.html", self.base), page.resolve().as_uri())
        self.assertEqual(scan.target_url("localhost:5173/arrow"), "http://localhost:5173/arrow")
        self.assertEqual(scan.target_url("https://speedwagon.example/"), "https://speedwagon.example/")
        with self.assertRaises(DesignBriefError):
            scan.target_url("requiem.html", self.base)

    def test_cli_exit_codes(self):
        code, out = run(["scan", "contrast", "#000", "#fff"])
        self.assertEqual(code, 0)
        self.assertIn("21.00:1", out)
        self.assertEqual(run(["scan", "contrast", "mauve", "#fff"])[0], 2)
        broken = self.base / "broken.css"
        broken.write_text(".card { color: #999; background: #fff; }\n")
        clean = self.base / "clean.css"
        clean.write_text(".sheet { color: #262d33; background: #fffdf5; }\n")
        self.assertEqual(run(["scan", "css", str(clean)])[0], 0)
        self.assertEqual(run(["scan", "css", str(clean), str(broken)])[0], 1)
        self.assertEqual(run(["scan", "css", str(self.base / "gone.css")])[0], 2)
        self.assertEqual(run(["scan", "page", str(self.base / "gone.html")])[0], 2)
        self.assertEqual(run(["scan", "page", str(clean), "--widths", "wide"])[0], 2)


THEME = """[gd_resource type="Theme" format=3]

[resource]
default_font_size = 16
Button/colors/font_color = Color(0.1, 0.1, 0.1, 1)
Button/colors/font_hover_color = Color(0.6, 0.6, 0.6, 1)
Button/colors/font_disabled_color = Color(0.8, 0.8, 0.8, 1)
Button/colors/font_outline_color = Color(1, 1, 1, 1)
Button/constants/h_separation = -2
Label/font_sizes/font_size = 16
"""

SCENE = """[gd_scene format=3]

[sub_resource type="LabelSettings" id="1"]
font_size = 32
font_color = Color(0, 0, 0, 0.5)

[node name="StarPlatinum" type="VBoxContainer"]
theme_override_constants/separation = -4
scale = Vector2(1.5, 2)

[node name="Jotaro" type="Label" parent="."]
theme_override_colors/font_color = Color(0.9, 0.9, 0.9, 1)
theme_override_font_sizes/font_size = 8
scale = Vector2(2, -1)

[node name="Ora" type="Button" parent="."]
theme_override_font_sizes/font_size = 12
theme_override_constants/margin_left = 4
"""


class GodotScanTest(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.base, ignore_errors=True)
        (self.base / "ui").mkdir()
        (self.base / "ui" / "joestar.tres").write_text(THEME)
        (self.base / "ui" / "stand.tscn").write_text(SCENE)
        (self.base / "project.godot").write_text('[display]\nwindow/stretch/mode="canvas_items"\n')
        for skipped in (".godot", "addons"):
            (self.base / skipped).mkdir()
            (self.base / skipped / "dio.tscn").write_text(SCENE)

    def report(self, **options):
        return scan.godot_report(self.base, **options)

    def test_contrast_is_judged_on_each_ground_given(self):
        findings, unchecked = self.report(grounds=["#fff", "#000"])
        text = "\n".join(findings)
        self.assertIn("ui/joestar.tres:6: Button/colors/font_hover_color Color(0.6, 0.6, 0.6, 1) is 2.85:1 on #fff", text)
        self.assertIn("ui/joestar.tres:5: Button/colors/font_color Color(0.1, 0.1, 0.1, 1) is 1.20:1 on #000", text)
        self.assertIn("ui/stand.tscn:12: theme_override_colors/font_color", text)
        self.assertIn("ui/stand.tscn:5: font_color Color(0, 0, 0, 0.5) is 3.98:1 on #fff, needs 4.5 (M-12)", text)
        self.assertNotIn("font_disabled_color", text)
        self.assertNotIn("font_outline_color", text)
        self.assertNotIn("dio.tscn", text)
        self.assertIn("1 font_disabled_color(s) skipped", "\n".join(unchecked))
        self.assertFalse([note for note in unchecked if "--ground" in note])

    def test_contrast_without_a_ground_is_not_checked(self):
        findings, unchecked = self.report()
        self.assertFalse([finding for finding in findings if ":1 on" in finding])
        self.assertIn("contrast of 4 text color(s) — pass --ground with the color text sits on", unchecked)
        with self.assertRaises(DesignBriefError):
            self.report(grounds=["mauve"])
        with self.assertRaises(DesignBriefError):
            self.report(grounds=["rgba(0, 0, 0, 0.5)"])

    def test_font_sizes(self):
        findings, unchecked = self.report()
        self.assertFalse([finding for finding in findings if "font size" in finding])
        self.assertIn("font sizes 8, 12, 16, 32 — pass --font-sizes with the sizes the project allows", unchecked)
        findings, unchecked = self.report(font_sizes=[8, 16, 32])
        self.assertIn("ui/stand.tscn:17: theme_override_font_sizes/font_size is 12, not one of 8, 16, 32 (M-12)", findings)
        self.assertEqual(len([finding for finding in findings if "not one of" in finding]), 1)
        self.assertFalse([note for note in unchecked if "--font-sizes" in note])
        scene = self.base / "ui" / "stand.tscn"
        scene.write_text(SCENE + '\n[node name="Dora" type="Label" parent="."]\ntheme_override_font_sizes/font_size = 24\n')
        self.assertIn("ui/stand.tscn:21: 4 font sizes in one scene (8, 12, 24, 32); at most three on a screen (M-12)",
                      self.report()[0])

    def test_overrides_are_counted_and_held_to_a_ceiling(self):
        findings, unchecked = self.report()
        self.assertIn("5 `theme_override_*` line(s) in 1 file(s), most in ui/stand.tscn (5) — pass --max-overrides "
                      "to hold the count (G-10)", unchecked)
        self.assertFalse([finding for finding in findings if "G-10" in finding])
        self.assertFalse([line for line in sum(self.report(max_overrides=5), []) if "G-10" in line])
        self.assertIn("5 `theme_override_*` line(s), over the 4 allowed; most in ui/stand.tscn (5) (G-10)",
                      self.report(max_overrides=4)[0])

    def test_negative_spacing_is_a_finding(self):
        layout = [finding for finding in self.report()[0] if "G-09" in finding]
        self.assertEqual(len(layout), 2)
        self.assertTrue(layout[0].startswith("ui/joestar.tres:9: Button/constants/h_separation is -2"))
        self.assertTrue(layout[1].startswith("ui/stand.tscn:8: theme_override_constants/separation is -4"))

    def test_pixel_holds_scaling_to_whole_numbers(self):
        self.assertFalse([line for line in sum(self.report(), []) if "P-0" in line or ".import" in line])
        findings, unchecked = self.report(pixel=True, font_sizes=[8, 16, 32])
        pixel = [finding for finding in findings if "P-01" in finding]
        self.assertEqual(pixel, [
            'project.godot: no `window/stretch/scale_mode="integer"`; the canvas scales by a fraction (P-01)',
            "ui/stand.tscn:9: scale is Vector2(1.5, 2); scale by whole numbers (P-01)",
        ])
        self.assertTrue([finding for finding in findings if finding.endswith("(P-04)")])
        self.assertIn("texture and font `.import` settings (filtering, mipmaps) are not read", unchecked)
        (self.base / "project.godot").write_text('[display]\nwindow/stretch/scale_mode="integer"\n')
        self.assertFalse([finding for finding in self.report(pixel=True)[0] if "project.godot" in finding])
        (self.base / "project.godot").unlink()
        self.assertIn("no project.godot here, so the stretch mode was not read (P-01)", self.report(pixel=True)[1])

    def test_cli(self):
        code, out = run(["scan", "godot", str(self.base), "--ground", "#fff", "#000", "--font-sizes", "8,16,32",
                         "--pixel", "--max-overrides", "2"])
        self.assertEqual(code, 1)
        self.assertIn("- ui/stand.tscn:8: theme_override_constants/separation is -4", out)
        self.assertIn("? 1 font_disabled_color(s) skipped", out)
        self.assertIn("not checked in %s" % self.base, out)
        clean = self.base / "speedwagon"
        clean.mkdir()
        (clean / "foundation.tres").write_text("[resource]\nLabel/colors/font_color = Color(0, 0, 0, 1)\n")
        code, out = run(["scan", "godot", str(clean), "--ground", "white"])
        self.assertEqual((code, out), (0, "0 finding(s) in %s\n" % clean))
        self.assertEqual(run(["scan", "godot", str(clean), "--font-sizes", "big"])[0], 2)
        self.assertEqual(run(["scan", "godot", str(self.base / "gone")])[0], 2)
        (clean / "foundation.tres").unlink()
        self.assertEqual(run(["scan", "godot", str(clean)])[0], 2)


PAGE = """<!doctype html><meta name=viewport content="width=device-width,initial-scale=1">
<body style="margin:0;font:16px sans-serif;background:#fff;color:#000">
<label for=stand style="display:block">Stand name</label>
<input id=stand style="font-size:16px;height:44px;width:200px">
<input id=bare style="font-size:12px;height:44px;width:200px">
<p>Read the <a href="#">Speedwagon report</a> first.</p>
<button style="width:30px;height:20px;padding:0;border:0;background:#000;color:#fff">go</button>
<div style="color:#ccc">Faint in a div</div>
<p style="color:#ccc">Faint <b>mixed</b> line</p>
<div style="background:linear-gradient(#000,#333);color:#fff">Over a gradient</div>
<div style="width:700px;height:1px"></div>
</body>
"""


@unittest.skipUnless(__import__("importlib").util.find_spec("playwright"), "needs design-brief[browser]")
class PageTest(unittest.TestCase):
    def test_a_page_is_judged_at_each_width(self):
        base = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, base)
        (base / "stand.html").write_text(PAGE)
        try:
            findings, unchecked = scan.page_report(scan.target_url("stand.html", base), [390, 1280])
        except DesignBriefError as error:
            self.skipTest(str(error))
        found = "\n".join(findings)
        self.assertIn("390px: the page scrolls sideways: 700px of content in 390", found)
        self.assertNotIn("1280px: the page scrolls sideways", found)
        self.assertIn("390px: button “go” is 30x20, needs 44 each way", found)
        self.assertNotIn("1280px: button", found)
        self.assertNotIn("Speedwagon report” is", found)
        self.assertEqual([f for f in findings if "has no name" in f],
                         ["390px: input has no name or label", "1280px: input has no name or label"])
        self.assertIn("390px: input is typed into at 12px", found)
        for words in ("“Faint in a div” in div is 1.61:1", "“Faint line” in p is 1.61:1", "“mixed” in b is 1.61:1"):
            self.assertIn(words, found)
        self.assertNotIn("Over a gradient", found)
        self.assertIn("390px: 1 text(s) over a picture, a gradient or a see-through ground", unchecked)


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
            "design_screen", "design_learn", "design_scan", "design_upgrade_check",
            "design_library", "design_record_pattern", "design_affected",
        })

    def test_scan_answers_a_bad_request_in_words(self):
        import asyncio
        from designbrief import serve
        server = serve.build_server(self.root)
        (self.root / "stand.css").write_text(".a { color: #999; background: #fff; }\n")

        def scan_with(**arguments):
            return str(asyncio.run(server.call_tool("design_scan", arguments)))

        self.assertIn("2.85:1", scan_with(mode="css", a="stand.css"))
        self.assertIn("no such stylesheet", scan_with(mode="css", a="gone.css"))
        self.assertIn("no such stylesheet", scan_with(mode="css", a=""))
        self.assertIn("widths are whole numbers", scan_with(mode="page", a="stand.css", widths="wide"))
        self.assertIn("neither a file nor a URL", scan_with(mode="page", a="gone.html"))
        self.assertIn("not a color this reads", scan_with(mode="contrast", a="mauve", b="#fff"))


if __name__ == "__main__":
    unittest.main()
