"""`context`: what bears on a design task, as a short read plan.

The pillars and the compass's test always lead: they are what a design is
judged by. Then the sections of the project's own design docs, the method and
the packs that the task's words hit, each as a path and a line range.
"""
from __future__ import annotations

import re
from pathlib import Path

from .project import KERNEL_REL, Project
from . import library

STOP = set(
    "a an and are as at be by for from how i in is it of on or our so that the this to we what "
    "when where which who why with should make add change new screen design ui".split()
)
HEADING = re.compile(r"^(#{1,3}) (.+?)\s*$")
ALWAYS = (("direction", re.compile(r"pillar", re.I)), ("compass", re.compile(r"the test", re.I)))


def sections(path: Path) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    found = []
    fenced = False
    for number, line in enumerate(lines, 1):
        if line.startswith("```"):
            fenced = not fenced
        match = None if fenced else HEADING.match(line)
        if match:
            if found:
                found[-1]["end"] = number - 1
            found.append({"heading": match.group(2), "start": number, "end": len(lines)})
    for section in found:
        section["body"] = "\n".join(lines[section["start"]: section["end"]])
    return found


def words(text: str) -> list[str]:
    return [word for word in re.findall(r"[a-z0-9][a-z0-9-]+", text.lower()) if word not in STOP]


def _files(project: Project) -> list[Path]:
    files = [project.path(key) for key in ("compass", "direction", "rules")]
    for key in ("screens", "references"):
        files += sorted(project.path(key).glob("*.md"))
    kernel = project.root / KERNEL_REL
    files += sorted((kernel / "method").glob("*.md")) + sorted((kernel / "packs").glob("*.md"))
    return [path for path in files if path.is_file()]


def _line(project: Project, path: Path, section: dict) -> str:
    size = len(section["body"].encode("utf-8")) / 1024.0
    return "  %s:%d-%d   %.1f KB  # %s" % (
        project.relative(path), section["start"], section["end"], size, section["heading"],
    )


def context(project: Project, task: str, limit: int = 8) -> str:
    terms = set(words(task))
    always, ranked = [], []
    for path in _files(project):
        for section in sections(path):
            if '```design-pattern' in section['body']:
                continue  # The visual pack already presents these structured records.
            for key, pattern in ALWAYS:
                if path == project.path(key) and pattern.search(section["heading"]):
                    always.append((path, section))
            heading = words(section["heading"])
            body = words(section["body"])
            score = sum(3 * heading.count(term) + min(body.count(term), 3) for term in terms)
            if score:
                ranked.append((score, -section["start"], path, section))
    ranked.sort(key=lambda item: (-item[0], str(item[2]), -item[1]))
    out = ["Design context for: %s" % task, "", "Always (what a design here is judged by):"]
    out += [_line(project, path, section) for path, section in always] or [
        "  none yet: the project has no ranked pillars or compass test. Write the brief with "
        "the owner before designing (.design-brief/method/process.md)."
    ]
    shown = {(path, section["start"]) for path, section in always}
    hits = [item for item in ranked if (item[2], item[3]["start"]) not in shown][:limit]
    out += ["", "For this task:"]
    out += [_line(project, path, section) for _, _, path, section in hits] or ["  nothing matched; read the rules and the screen map."]
    out += ["", library.packet(project, task, compact=True)]
    out += ["", "Packs: %s. Method: %s/method/ (process, principles, feedback, references, validation, templates)." % (
        ", ".join(project.packs) or "none", KERNEL_REL,
    )]
    return "\n".join(out)
