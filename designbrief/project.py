"""A project's settings and the files the kernel owns in it.

The settings live in `.design-brief/config.json`: which packs the project uses
and where it keeps each design doc. The manifest beside it records the kernel
files as they were written, so a local edit and an upgrade can be told apart.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from . import __version__

PACKAGE = Path(__file__).resolve().parent
CONFIG_REL = ".design-brief/config.json"
MANIFEST_REL = ".design-brief/manifest.json"
KERNEL_REL = ".design-brief"
SKILL_REL = ".claude/skills"
SKILLS = ("ui-design", "design-reference")
CARD_HEADINGS = ["What it does", "Why it works there", "The principle", "Fit", "Here", "Proof"]
PATH_KEYS = ("index", "compass", "direction", "rules", "screens", "references", "feedback_log", "capture")


class DesignBriefError(Exception):
    """Something the caller can fix; the message says what."""


def available_packs() -> list[str]:
    return sorted(path.stem for path in (PACKAGE / "packs").glob("*.md"))


def default_paths(design_dir: str, docs_root: str) -> dict:
    return {
        "index": "%s/index.md" % design_dir,
        "compass": "%s/compass.md" % design_dir,
        "direction": "%s/direction.md" % design_dir,
        "rules": "%s/rules.md" % design_dir,
        "screens": "%s/screens" % design_dir,
        "references": "%s/references" % design_dir,
        "feedback_log": "%s/feedback-log.md" % design_dir,
        "capture": "%s/meta/capture" % docs_root,
    }


def find_root(start: Path) -> Path:
    """The nearest folder upward that is set up, else the nearest git root."""
    start = Path(start).resolve()
    for folder in (start, *start.parents):
        if (folder / CONFIG_REL).exists():
            return folder
    for folder in (start, *start.parents):
        if (folder / ".git").exists():
            return folder
    return start


class Project:
    def __init__(self, root: Path, config: dict):
        self.root = Path(root)
        self.config = config

    @classmethod
    def load(cls, root: Path) -> "Project":
        path = Path(root) / CONFIG_REL
        if not path.exists():
            raise DesignBriefError("%s is not set up: run `design-brief init` there" % root)
        try:
            config = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            raise DesignBriefError("%s is not valid JSON: %s" % (CONFIG_REL, error))
        missing = [key for key in PATH_KEYS if key not in config.get("paths", {})]
        if missing:
            raise DesignBriefError("%s names no path for: %s" % (CONFIG_REL, ", ".join(missing)))
        unknown = [pack for pack in config.get("packs", []) if pack not in available_packs()]
        if unknown:
            raise DesignBriefError(
                "%s names packs this kernel does not have: %s (it has %s)"
                % (CONFIG_REL, ", ".join(unknown), ", ".join(available_packs()))
            )
        return cls(root, config)

    def save(self) -> None:
        path = self.root / CONFIG_REL
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.config, indent=2) + "\n", encoding="utf-8")

    @property
    def packs(self) -> list[str]:
        return list(self.config.get("packs", []))

    @property
    def docs_root(self) -> str:
        return self.config.get("docs_root", "docs")

    @property
    def card_headings(self) -> list[str]:
        return list(self.config.get("card_headings") or CARD_HEADINGS)

    @property
    def spec_sections(self) -> list[str]:
        """Extra spec headings this project requires, named in its settings."""
        return list(self.config.get("spec_sections") or [])

    def rel(self, key: str) -> str:
        return self.config["paths"][key]

    def path(self, key: str) -> Path:
        return self.root / self.rel(key)

    @property
    def screens_index(self) -> Path:
        return self.path("screens") / "index.md"

    @property
    def references_index(self) -> Path:
        return self.path("references") / "index.md"

    def link(self, rel: str) -> str:
        """A wikilink from the docs root, or the path in backticks outside it."""
        rel = str(rel)
        prefix = self.docs_root.rstrip("/") + "/"
        if rel.startswith(prefix) and rel.endswith(".md"):
            return "[[%s]]" % rel[len(prefix):-3]
        return "`%s`" % rel

    def relative(self, path: Path) -> str:
        return Path(path).resolve().relative_to(self.root.resolve()).as_posix()

    def project_id(self) -> str:
        """A name for this project that says nothing about it."""
        return hashlib.sha256(str(self.root.resolve()).encode()).hexdigest()[:8]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def kernel_files(packs: list[str]) -> dict:
    """Where each kernel-owned file goes in a project, and where it comes from."""
    files = {}
    for source in sorted((PACKAGE / "method").glob("*.md")):
        files["%s/method/%s" % (KERNEL_REL, source.name)] = source
    for pack in packs:
        files["%s/packs/%s.md" % (KERNEL_REL, pack)] = PACKAGE / "packs" / ("%s.md" % pack)
    for skill in SKILLS:
        files["%s/%s/SKILL.md" % (SKILL_REL, skill)] = PACKAGE / "skills" / skill / "SKILL.md"
    return files


def read_manifest(root: Path) -> dict:
    path = Path(root) / MANIFEST_REL
    if not path.exists():
        return {"version": "", "files": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def write_manifest(root: Path, files: dict) -> None:
    path = Path(root) / MANIFEST_REL
    path.parent.mkdir(parents=True, exist_ok=True)
    body = {"version": __version__, "files": dict(sorted(files.items()))}
    path.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
