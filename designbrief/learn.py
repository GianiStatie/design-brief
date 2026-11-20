"""`learn`: carry a lesson from a project back to the kernel.

A lesson waits in the kernel's `inbox/` until its owner promotes it into the
method or a pack. The kernel is written as if public, so a lesson says what went
wrong and never where: anything that looks like it names the project is
refused before it is written.
"""
from __future__ import annotations

import datetime
import os
import re
from pathlib import Path

from . import __version__
from .project import PACKAGE, DesignBriefError, Project, available_packs, slugify

HOME_ENV = "DESIGN_BRIEF_HOME"
OUTBOX_REL = ".design-brief/outbox"
PATTERNS = (
    (re.compile(r"(?:/Users/|/home/|~/|\b[A-Za-z]:\\)"), "a path on someone's machine"),
    (re.compile(r"\b[\w.-]+/[\w./-]*\.[A-Za-z]{1,5}\b"), "a file path"),
    (re.compile(r"\bres://"), "a resource path"),
    (re.compile(r"https?://"), "a link"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "an email address"),
    (re.compile(r"\bC-\d{4}-\d{2}-\d{2}-\d{2}\b"), "a capture tag"),
    (re.compile(r"\b(?:D|REF)-\d+\b"), "a decision or card number"),
)


def kernel_home() -> Path | None:
    """The kernel's checkout, if this machine has one: where the inbox is."""
    named = os.environ.get(HOME_ENV)
    if named:
        return Path(named).expanduser()
    parent = PACKAGE.parent
    if (parent / "inbox").is_dir() and (parent / "pyproject.toml").exists():
        return parent
    return None


def _names(project: Project) -> list[str]:
    name = project.root.resolve().name.lower()
    words = {name, name.replace("-", " ").replace("_", " ")}
    words.update(part for part in re.split(r"[-_ ]+", name) if len(part) >= 6)
    words.update(str(word).lower() for word in project.config.get("private_words", []))
    return sorted(word for word in words if word)


def leaks(text: str, project: Project = None) -> list[str]:
    """Why this text cannot go in the kernel; empty when it can."""
    reasons = []
    for pattern, what in PATTERNS:
        match = pattern.search(text)
        if match:
            reasons.append("it has %s (%s)" % (what, match.group(0)))
    if project is not None:
        lowered = text.lower()
        for word in _names(project):
            if re.search(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(word), lowered):
                reasons.append("it names the project or one of its private words (%s)" % word)
    return reasons


def learn(project: Project, lesson: str, layer: str, today: str = "", home: Path = None) -> str:
    layers = ["method"] + available_packs()
    if layer not in layers:
        raise DesignBriefError("layer is one of: %s" % ", ".join(layers))
    lesson = lesson.strip()
    if len(lesson.split()) < 6:
        raise DesignBriefError("a lesson says what went wrong and what to do instead, in a sentence or two")
    reasons = leaks(lesson, project)
    if reasons:
        raise DesignBriefError(
            "not written. The kernel is shared, so a lesson cannot say where it came from: "
            + "; ".join(reasons) + ". Say what went wrong, without the project."
        )
    today = today or datetime.date.today().isoformat()
    home = home or kernel_home()
    folder = (home / "inbox") if home else (project.root / OUTBOX_REL)
    folder.mkdir(parents=True, exist_ok=True)
    stem = "%s-%s-%s" % (today, layer, slugify(" ".join(lesson.split()[:6]))[:48].strip("-"))
    path = folder / ("%s.md" % stem)
    count = 2
    while path.exists():
        path = folder / ("%s-%d.md" % (stem, count))
        count += 1
    path.write_text(
        "---\nlayer: %s\ndate: %s\nproject: %s\nkernel: %s\n---\n\n%s\n"
        % (layer, today, project.project_id(), __version__, lesson),
        encoding="utf-8",
    )
    if home:
        return (
            "written to the kernel's inbox, uncommitted, for its owner to review: %s\n"
            "Nothing in the kernel has changed yet: a lesson joins the method or a pack when it is promoted."
            % path
        )
    return (
        "no kernel checkout on this machine (set %s to one): kept in %s until it can be sent"
        % (HOME_ENV, project.relative(path))
    )


def inbox(home: Path = None) -> str:
    """The lessons waiting, by layer, and how many projects sent each layer's."""
    home = home or kernel_home()
    if not home or not (home / "inbox").is_dir():
        return "no kernel checkout on this machine (set %s to one)" % HOME_ENV
    by_layer = {}
    for path in sorted((home / "inbox").glob("*.md")):
        if path.name == "README.md":
            continue
        head, _, body = path.read_text(encoding="utf-8").partition("\n---\n")
        fields = dict(
            (key.strip(), value.strip())
            for key, _, value in (line.partition(":") for line in head.splitlines()) if value
        )
        by_layer.setdefault(fields.get("layer", "?"), []).append(
            (fields.get("project", "?"), path.name, " ".join(body.split()))
        )
    if not by_layer:
        return "the inbox is empty"
    lines = []
    for layer in sorted(by_layer):
        entries = by_layer[layer]
        lines.append("%s: %d waiting, from %d project(s)" % (layer, len(entries), len({e[0] for e in entries})))
        lines += ["  [%s] %s\n      %s" % (project, name, text[:200]) for project, name, text in entries]
    return "\n".join(lines)
