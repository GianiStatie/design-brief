"""The records a design session leaves: a remark, a reference card, a screen spec.

Each is written from the kernel's template with its number and its index row
filled in, so the bookkeeping is never the reason one is skipped.
"""
from __future__ import annotations

import datetime
import re
from pathlib import Path

from .install import render
from .project import DesignBriefError, Project, slugify

TAG = re.compile(r"C-\d{4}-\d{2}-\d{2}-\d{2}")
KINDS = ("direction", "rule", "checkable", "workflow", "one-off", "reference")
SEEN = ("first-hand", "second-hand")
VERDICTS = ("take", "adapt", "reject", "parked")
STATUSES = ("proposed", "proven", "kept", "dropped")
LINK = re.compile(r"\[\[[^\]]*\]\]")


def cells(line: str) -> list[str]:
    """A table row's cells; a `|` inside a wikilink is not a separator."""
    held = []

    def hold(match):
        held.append(match.group(0))
        return "\x00%d\x00" % (len(held) - 1)

    masked = LINK.sub(hold, line.strip())
    parts = [part.strip() for part in masked.strip("|").split("|")]
    return [re.sub(r"\x00(\d+)\x00", lambda m: held[int(m.group(1))], part) for part in parts]


def _cell(text: str) -> str:
    return " ".join(str(text).split())


def append_row(path: Path, heading: str, header: list[str], row: list[str]) -> None:
    """Add a row to the table under `heading`, creating either if missing."""
    line = "| %s |" % " | ".join(_cell(cell) for cell in row)
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    start = next((i for i, text in enumerate(lines) if text.strip() == "## %s" % heading), None)
    if start is None:
        lines += ["", "## %s" % heading, ""]
        start = len(lines) - 2
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    last = max((i for i in range(start, end) if lines[i].lstrip().startswith("|")), default=None)
    if last is None:
        while end > start + 1 and not lines[end - 1].strip():
            end -= 1
        table = ["", "| %s |" % " | ".join(header), "|%s|" % "|".join("---" for _ in header), line]
        lines[end:end] = table
    else:
        lines.insert(last + 1, line)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8")


def _now(now) -> datetime.datetime:
    return now or datetime.datetime.now()


def capture(project: Project, quote: str, title: str, summary: str, now=None) -> str:
    """Append a capture entry tagged `ui`, and return its tag."""
    now = _now(now)
    day = now.date().isoformat()
    path = project.path("capture") / ("%s.md" % day)
    text = path.read_text(encoding="utf-8") if path.exists() else "# Capture — %s\n" % day
    numbers = [int(n) for n in re.findall(r"^## C-%s-(\d{2})" % day, text, flags=re.M)]
    tag = "C-%s-%02d" % (day, max(numbers, default=0) + 1)
    said = [line.strip().strip('"') for line in quote.strip().splitlines() if line.strip()]
    quoted = "\n\n".join('> "%s"' % line for line in said)
    entry = "\n## %s — %s\n\n%s\n\nRecorded %s. Tags: ui. Summary: %s\n" % (
        tag, _cell(title), quoted, now.strftime("%Y-%m-%d %H:%M"), summary or "not landed yet",
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip("\n") + "\n" + entry, encoding="utf-8")
    return tag


def remark(
    project: Project, title: str, kind: str, landed: str = "", quote: str = "",
    tag: str = "", screen: str = "", now=None,
) -> str:
    """Log an owner remark: the capture entry if there is none, and the row."""
    kind = kind.lower()
    if kind not in KINDS:
        raise DesignBriefError("kind is one of: %s" % ", ".join(KINDS))
    if tag and not TAG.fullmatch(tag):
        raise DesignBriefError("a capture tag looks like C-YYYY-MM-DD-NN, not %r" % tag)
    if not tag and not quote:
        raise DesignBriefError("give the owner's words (quote), or the tag of the entry that has them")
    now = _now(now)
    if not tag:
        tag = capture(project, quote, title, landed, now)
    text = _cell(title) + (" (%s)" % screen if screen else "")
    append_row(
        project.path("feedback_log"), "Feedback log",
        ["Date", "Capture", "Remark", "Kind", "Landed in"],
        [tag[2:12], tag, text, kind.capitalize(), landed or "not landed yet"],
    )
    note = "" if landed else "; it has not landed yet, and `check` fails until its row says where"
    return "%s logged in %s%s" % (tag, project.rel("feedback_log"), note)


def _next_card(project: Project) -> int:
    numbers = [
        int(match.group(1))
        for path in project.path("references").glob("ref-*.md")
        for match in [re.match(r"ref-(\d+)", path.name)] if match
    ]
    return max(numbers, default=0) + 1


def card(
    project: Project, source: str, idea: str, problem: str = "", asked: str = "",
    seen: str = "second-hand", verdict: str = "parked", target: str = "", evidence: str = "",
) -> str:
    """Write a reference card with the next number, and its row in the index."""
    if seen not in SEEN:
        raise DesignBriefError("seen is one of: %s" % ", ".join(SEEN))
    if verdict not in VERDICTS:
        raise DesignBriefError("verdict is one of: %s" % ", ".join(VERDICTS))
    if seen == "second-hand" and verdict in ("take", "adapt"):
        raise DesignBriefError(
            "a second-hand reference cannot be taken or adapted: look at the real thing, or park it"
        )
    number = _next_card(project)
    ident = "REF-%03d" % number
    name = "ref-%03d-%s.md" % (number, slugify("%s %s" % (source.split("—")[0], idea))[:60].strip("-"))
    path = project.path("references") / name
    headings = "\n\n".join("## %s" % heading for heading in project.card_headings)
    text = render("card.md", project, {
        "id": ident, "source": _cell(source), "idea": _cell(idea), "asked": _cell(asked),
        "problem": _cell(problem), "seen": seen, "evidence": _cell(evidence),
        "verdict": verdict, "target": _cell(target), "headings": headings,
    })
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    rel = project.relative(path)
    append_row(
        project.references_index, "Cards",
        ["Card", "Source", "Idea", "Verdict", "Status"],
        [project.link(rel), source, idea, verdict, "proposed"],
    )
    return rel


def screen(project: Project, name: str, purpose: str = "") -> str:
    """Write a screen spec from the template, and its row in the screen map."""
    slug = slugify(name)
    if not slug or slug == "index":
        raise DesignBriefError("a screen needs a name that is not empty or 'index'")
    path = project.path("screens") / ("%s.md" % slug)
    if path.exists():
        raise DesignBriefError("%s exists already" % project.relative(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render("screen.md", project, {"name": _cell(name)}), encoding="utf-8")
    rel = project.relative(path)
    append_row(
        project.screens_index, "Screen map",
        ["Screen", "Spec", "Purpose", "Status"],
        [name, project.link(rel), purpose, "proposed"],
    )
    return rel
