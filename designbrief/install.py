"""`init` and `upgrade`: set a project up, and keep its kernel files current.

The kernel owns the method, the packs and the two skills it copies in. The
project owns its design docs: they are written once as starting files and never
touched again.
"""
from __future__ import annotations

import datetime
import re
from pathlib import Path

from . import __version__
from .project import (
    CONFIG_REL,
    PACKAGE,
    DesignBriefError,
    Project,
    available_packs,
    default_paths,
    digest,
    kernel_files,
    read_manifest,
    write_manifest,
)

STARTERS = (
    ("index", "index.md"),
    ("compass", "compass.md"),
    ("direction", "direction.md"),
    ("rules", "rules.md"),
    ("feedback_log", "feedback-log.md"),
)


def render(template: str, project: Project, values: dict = None) -> str:
    text = (PACKAGE / "templates" / template).read_text(encoding="utf-8")
    links = {
        "screens_index": project.relative(project.screens_index),
        "references_index": project.relative(project.references_index),
    }
    for key in ("compass", "direction", "rules", "feedback_log", "index"):
        links[key] = project.rel(key)
    for key, rel in links.items():
        text = text.replace("{{link:%s}}" % key, project.link(rel))
    text = text.replace("{{packs}}", ", ".join(project.packs) or "none")
    for key, value in (values or {}).items():
        text = text.replace("{{%s}}" % key, str(value))
    return text


def scaffold(project: Project) -> list[str]:
    """Write each starting doc the project does not have yet."""
    targets = [(project.path(key), template) for key, template in STARTERS]
    targets.append((project.screens_index, "screens-index.md"))
    targets.append((project.references_index, "references-index.md"))
    written = []
    for path, template in targets:
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render(template, project), encoding="utf-8")
        written.append(project.relative(path))
    return written


class Sync:
    """What an upgrade would do, or did."""

    def __init__(self):
        self.added, self.changed, self.removed, self.edited = [], [], [], []
        self.version_changed = False

    @property
    def stale(self) -> bool:
        return bool(self.added or self.changed or self.removed or self.version_changed)

    def lines(self) -> list[str]:
        out = ["  version metadata: refresh to %s" % __version__] if self.version_changed else []
        for label, items in (
            ("added", self.added),
            ("changed", self.changed),
            ("removed", self.removed),
            ("edited here, left alone", self.edited),
        ):
            out += ["  %s: %s" % (label, rel) for rel in items]
        return out


def version_key(value: str) -> tuple:
    """Release versions use three numeric components, compared numerically."""
    if not isinstance(value, str) or not re.fullmatch(r"\d+\.\d+\.\d+", value):
        raise DesignBriefError("invalid kernel version %r: restore the release version in config/manifest" % value)
    return tuple(int(part) for part in value.split('.'))


def check_version(project: Project) -> bool:
    """Refuse a downgrade before writing anything, even when forced."""
    manifest = read_manifest(project.root)
    versions = [project.config.get("version"), manifest.get("version")]
    current = version_key(__version__)
    for value in versions:
        if value not in (None, "") and version_key(value) > current:
            raise DesignBriefError(
                "project version %s is newer than running kernel %s (%s): update the executable's "
                "installation first; upgrade and --force cannot downgrade it"
                % (value, __version__, PACKAGE)
            )
    return any(value != __version__ for value in versions)


def sync(project: Project, write: bool = True, force: bool = False) -> Sync:
    """Bring the project's kernel files to this kernel's version.

    A file edited in the project is left alone unless `force`: the edit is
    either a lesson for the kernel (`learn`) or a rule for the project's own
    docs, and overwriting it silently would lose it.
    """
    root = project.root
    version_changed = check_version(project)
    recorded = read_manifest(root)["files"]
    wanted = kernel_files(project.packs)
    result = Sync()
    result.version_changed = version_changed
    files = {}
    for rel, source in wanted.items():
        data = source.read_bytes()
        target = root / rel
        new = digest(data)
        if not target.exists():
            result.added.append(rel)
        else:
            current = digest(target.read_bytes())
            if current == new:
                files[rel] = new
                continue
            if current != recorded.get(rel) and not force:
                # Edited here, or a file of the project's own under the same name.
                result.edited.append(rel)
                if rel in recorded:
                    files[rel] = recorded[rel]
                continue
            result.changed.append(rel)
        files[rel] = new
        if write:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    for rel in sorted(set(recorded) - set(wanted)):
        target = root / rel
        if not target.exists():
            continue
        if digest(target.read_bytes()) != recorded[rel] and not force:
            result.edited.append(rel)
            files[rel] = recorded[rel]
            continue
        result.removed.append(rel)
        if write:
            target.unlink()
    if write:
        write_manifest(root, files)
        project.config["version"] = __version__
        project.save()
    return result


def init(root: Path, packs: list[str] = None, design_dir: str = "", docs_root: str = "", today: str = "") -> tuple:
    """Set a project up. Running it again keeps the settings and adds packs."""
    root = Path(root)
    unknown = [pack for pack in packs or [] if pack not in available_packs()]
    if unknown:
        raise DesignBriefError(
            "no such pack: %s (there is %s)" % (", ".join(unknown), ", ".join(available_packs()))
        )
    if (root / CONFIG_REL).exists():
        project = Project.load(root)
        check_version(project)
        for pack in packs or []:
            if pack not in project.config["packs"]:
                project.config["packs"].append(pack)
    else:
        docs_root = docs_root or "docs"
        design_dir = design_dir or "%s/design" % docs_root
        project = Project(root, {
            "version": __version__,
            "packs": list(packs or []),
            "docs_root": docs_root,
            "paths": default_paths(design_dir, docs_root),
            "feedback_since": today or datetime.date.today().isoformat(),
            "private_words": [],
        })
    project.save()
    return project, scaffold(project), sync(project)
