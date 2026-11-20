"""`check`: is the design bookkeeping still true?

For a project: its kernel files are the kernel's, every reference card is
whole and indexed, every screen spec is on the screen map, and every owner
remark tagged `ui` has a row saying where it landed. For the kernel itself:
every pack rule names a principle that exists and does not repeat it.
"""
from __future__ import annotations

import re
from pathlib import Path

from . import learn
from .install import sync
from .project import PACKAGE, SKILL_REL, Project
from .records import SEEN, STATUSES, TAG, VERDICTS, cells

CARD_FIELDS = ("id", "source", "asked", "problem", "seen", "evidence", "verdict", "target", "status")
ENTRY = re.compile(r"^## (C-\d{4}-\d{2}-\d{2}-\d{2})\b.*$", re.M)
FENCE = re.compile(r"^```.*?^```", re.M | re.S)
LANDED = re.compile(r"\[\[|`[^`]+`|\]\(")
PRINCIPLE = re.compile(r"^- \*\*(M-\d{2})\*\* (.*)$")
PACK_RULE = re.compile(r"^- \*\*([A-Z]-\d{2})\*\* \(([^)]*)\) (.*)$")


def front_matter(text: str) -> dict:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end < 0:
        return {}
    fields = {}
    for line in text[4:end].splitlines():
        key, sep, value = line.partition(":")
        if sep and key.strip() and not key.startswith(" "):
            fields[key.strip()] = value.strip()
    return fields


def check_kernel_files(project: Project) -> list[str]:
    result = sync(project, write=False)
    problems = [
        "%s is behind the kernel: run `design-brief upgrade`" % rel
        for rel in result.added + result.changed + result.removed
    ]
    problems += [
        "%s was edited here; it is the kernel's. Move the change to the project's own docs, "
        "or send it with `design-brief learn`, then `design-brief upgrade --force`" % rel
        for rel in result.edited
    ]
    return problems


def check_cards(project: Project) -> list[str]:
    folder = project.path("references")
    index = project.references_index.read_text(encoding="utf-8") if project.references_index.exists() else ""
    problems = []
    seen_ids = {}
    for path in sorted(folder.glob("ref-*.md")):
        rel = project.relative(path)
        text = path.read_text(encoding="utf-8")
        fields = front_matter(text)
        for field in CARD_FIELDS:
            if field not in fields:
                problems.append("%s: no `%s:` in its front matter" % (rel, field))
        for field, allowed in (("seen", SEEN), ("verdict", VERDICTS), ("status", STATUSES)):
            if field in fields and fields[field] not in allowed:
                problems.append("%s: `%s: %s` is not one of %s" % (rel, field, fields[field], ", ".join(allowed)))
        if fields.get("seen") == "second-hand" and fields.get("verdict") in ("take", "adapt"):
            problems.append("%s: a second-hand reference cannot be `%s`; look at the real thing or park it" % (rel, fields["verdict"]))
        for field in ("source", "problem"):
            if field in fields and not fields[field]:
                problems.append("%s: `%s:` is empty" % (rel, field))
        ident = fields.get("id", "")
        if ident in seen_ids:
            problems.append("%s: %s is also %s" % (rel, ident, seen_ids[ident]))
        seen_ids[ident] = rel
        headings = set(re.findall(r"^## (.+?)\s*$", text, flags=re.M))
        for heading in project.card_headings:
            if heading not in headings:
                problems.append("%s: no `## %s` section" % (rel, heading))
        if path.stem not in index:
            problems.append("%s: no row in %s" % (rel, project.relative(project.references_index)))
    return problems


def _has_section(text: str, name: str) -> bool:
    """A heading of that name, or a line that opens with it in bold."""
    return bool(re.search(r"^#{1,6}\s*%s\s*$|^\s*[-*]?\s*\*\*%s[:.\s*]" % (name, name), text, flags=re.M | re.I))


RECORD_LINE = re.compile(r"^\s*[-*]\s*(?:\*\*)?([^:*\n]+?)(?:\*\*)?:(?:\*\*)?[ \t]*(.*)$", re.M)
NOT_DONE = re.compile(r"^not done\b", re.I)


def record_lines(spec: str) -> list[tuple]:
    """Each `- Name: value` line of a spec's Record section."""
    section = re.search(r"^#{1,6}\s*Record\s*$(.*?)(?=^#{1,6}\s|\Z)", spec, flags=re.M | re.S)
    return RECORD_LINE.findall(section.group(1)) if section else []


def open_records(project: Project) -> list[str]:
    """Record lines that say a step was not done: listed, not failed."""
    notes = []
    folder = project.path("screens")
    for path in sorted(folder.glob("*.md")) if folder.exists() else []:
        for name, value in record_lines(path.read_text(encoding="utf-8")):
            if NOT_DONE.match(value.strip()):
                notes.append("%s: %s — %s" % (project.relative(path), name.strip(), value.strip()))
    return notes


def check_screens(project: Project) -> list[str]:
    folder = project.path("screens")
    if not folder.exists():
        return []
    index_path = project.screens_index
    if not index_path.exists():
        return ["%s is missing: the screen map" % project.relative(index_path)]
    index = index_path.read_text(encoding="utf-8")
    problems = []
    stems = set()
    for path in sorted(folder.glob("*.md")):
        if path.name == "index.md":
            continue
        stems.add(path.stem)
        spec = path.read_text(encoding="utf-8")
        if not re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(path.stem), index):
            problems.append("%s: not on the screen map in %s" % (project.relative(path), project.relative(index_path)))
        if not _has_section(spec, "States?"):
            problems.append("%s: no States section; first visit, empty, loading, failed, locked, "
                            "and each control's rest, current, pressed, disabled" % project.relative(path))
        for heading in project.spec_sections:
            if not _has_section(spec, re.escape(heading)):
                problems.append("%s: no `%s` section" % (project.relative(path), heading))
        for name, value in record_lines(spec):
            if not value.strip():
                problems.append(
                    "%s: Record has nothing for `%s`; a path, \"does not apply: why\" or \"not done: why\""
                    % (project.relative(path), name.strip())
                )
    link = project.link("%s/x.md" % project.rel("screens"))
    if link.startswith("[["):
        for stem in re.findall(r"\[\[%s([\w-]+)[\]|#]" % re.escape(link[2:-3]), index):
            if stem not in stems and stem != "index":
                problems.append("%s links to a spec that does not exist: %s" % (project.relative(index_path), stem))
    return problems


def ui_entries(project: Project) -> list[tuple]:
    """Capture entries tagged `ui`, from the day the loop began here."""
    folder = project.path("capture")
    since = project.config.get("feedback_since", "")
    found = []
    if not folder.exists():
        return found
    for path in sorted(folder.glob("*.md")):
        if path.stem < since:
            continue
        text = path.read_text(encoding="utf-8")
        marks = list(ENTRY.finditer(text))
        for i, mark in enumerate(marks):
            body = text[mark.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
            tags = re.search(r"\bTags:\s*([^.\n]*)", body)
            if tags and "ui" in [tag.strip().lower() for tag in tags.group(1).split(",")]:
                found.append((mark.group(1), project.relative(path)))
    return found


def check_feedback(project: Project) -> list[str]:
    path = project.path("feedback_log")
    rel = project.rel("feedback_log")
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    problems = []
    logged = set()
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        tags = TAG.findall(line)
        if not tags:
            continue
        logged.update(tags)
        row = cells(line)
        if not LANDED.search(row[-1]):
            problems.append("%s: the row for %s does not say where it landed (a link or a path)" % (rel, tags[0]))
    for tag, source in ui_entries(project):
        if tag not in logged:
            problems.append("%s in %s is tagged ui and has no row in %s" % (tag, source, rel))
    return problems


def check_skills(project: Project) -> list[str]:
    """A skill is instructions: a capture tag in one is history that belongs in the log."""
    problems = []
    for path in sorted((project.root / SKILL_REL).glob("*/SKILL.md")):
        prose = FENCE.sub("", path.read_text(encoding="utf-8"))
        tags = TAG.findall(prose)
        if tags:
            problems.append(
                "%s carries %d capture tag(s) (%s…): a skill says what to do now; the reason "
                "stays in the feedback log (.design-brief/method/feedback.md)"
                % (project.relative(path), len(tags), tags[0])
            )
    return problems


def check_project(project: Project) -> list[str]:
    problems = []
    for key in ("compass", "direction", "rules", "feedback_log"):
        if not project.path(key).exists():
            problems.append("%s is missing (%s in the settings)" % (project.rel(key), key))
    problems += check_kernel_files(project)
    problems += check_cards(project)
    problems += check_screens(project)
    problems += check_feedback(project)
    problems += check_skills(project)
    return problems


def principles(package: Path = PACKAGE) -> dict:
    """Each principle's id and its text, joined over its wrapped lines."""
    return _rules(package / "method" / "principles.md", PRINCIPLE, text_group=2)


def _rules(path: Path, pattern, text_group: int) -> dict:
    found = {}
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        match = pattern.match(line)
        if match:
            current = match.group(1)
            found[current] = {"refs": match.group(2) if text_group == 3 else "", "text": match.group(text_group)}
        elif current and line.startswith("  ") and line.strip():
            found[current]["text"] += " " + line.strip()
        else:
            current = None
    return found


def _plain(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]+", "", text.lower())


def check_kernel(package: Path = PACKAGE, inbox: Path = None) -> list[str]:
    problems = []
    known = principles(package)
    if not known:
        problems.append("method/principles.md has no `- **M-NN**` lines")
    sentences = {
        ident: [_plain(s) for s in re.split(r"(?<=[.!?])\s+", rule["text"]) if len(s.split()) >= 6]
        for ident, rule in known.items()
    }
    owners = {}
    for path in sorted((package / "packs").glob("*.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if re.match(r"^- \*\*[A-Z]-\d{2}\*\*", line) and not PACK_RULE.match(line):
                problems.append("packs/%s: `%s` names no principle; write (M-NN) or (platform-only)" % (path.name, line[:40]))
        for ident, rule in _rules(path, PACK_RULE, text_group=3).items():
            where = "packs/%s %s" % (path.name, ident)
            if ident in owners:
                problems.append("%s: the id is also in %s" % (where, owners[ident]))
            owners[ident] = "packs/%s" % path.name
            refs = [ref.strip() for ref in rule["refs"].split(",")]
            if refs == ["platform-only"]:
                continue
            for ref in refs:
                if ref not in known:
                    problems.append("%s: (%s) is not a principle, nor `platform-only`" % (where, ref))
                    continue
                plain = _plain(rule["text"])
                if any(sentence in plain for sentence in sentences[ref]):
                    problems.append("%s repeats %s word for word; say only what this platform adds" % (where, ref))
    if inbox and inbox.is_dir():
        for path in sorted(inbox.glob("*.md")):
            if path.name == "README.md":
                continue
            for reason in learn.leaks(path.read_text(encoding="utf-8").split("\n---", 1)[-1]):
                problems.append("inbox/%s: %s" % (path.name, reason))
    return problems
