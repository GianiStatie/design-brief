"""The MCP server for one project: `design-brief serve`.

The same commands as the CLI, as tools an agent calls. Nothing here commits:
each tool writes files and the project's own rules decide what happens next.
Needs `design-brief[mcp]`.
"""
from __future__ import annotations

from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from . import check as check_mod, context as context_mod, install, learn as learn_mod, records, scan as scan_mod
from .project import DesignBriefError, Project, available_packs
from . import library

READ_ONLY = ToolAnnotations(read_only_hint=True, open_world_hint=False)
READS_PAGES = ToolAnnotations(read_only_hint=True, open_world_hint=True)
WRITES = ToolAnnotations(read_only_hint=False, destructive_hint=False, open_world_hint=False)

INSTRUCTIONS = (
    "Design bookkeeping for this repository. Before designing or changing an interface, call "
    "design_context with the task. When the owner remarks on the design, land the remark in a "
    "doc, a rule or a check, then call design_remark. When the owner names another product as "
    "inspiration, follow the design-reference skill and record the result with design_card. "
    "Run design_scan on the numbers (contrast, tap targets, sideways scroll) and design_check before saying a "
    "design task is done. No tool here commits."
)


def _guard(call) -> str:
    try:
        return call()
    except DesignBriefError as error:
        return "design-brief: %s" % error


def build_server(root: Path) -> MCPServer:
    root = Path(root)
    server = MCPServer("design-brief", instructions=INSTRUCTIONS)

    def project() -> Project:
        return Project.load(root)

    @server.tool(
        description="What bears on a design task here: the ranked pillars and the compass test, then "
        "the rules, screen specs, reference cards, method and pack sections it touches, as paths and line ranges to read.",
        annotations=READ_ONLY,
    )
    def design_context(task: str, limit: int = 8) -> str:
        return _guard(lambda: context_mod.context(project(), task, limit))

    @server.tool(description='Retrieve scoped visual patterns, image paths, fixed choices, candidates, rejections and evidence gaps by design problem.', annotations=READ_ONLY)
    def design_library(task: str, limit: int = 3) -> str:
        return _guard(lambda: library.packet(project(), task, limit))

    @server.tool(description='Find reference cards and consuming screens requiring revalidation after shared files change.', annotations=READ_ONLY)
    def design_affected(paths: list[str]) -> str:
        return _guard(lambda: library.affected(project(), paths))

    @server.tool(description='Append a versioned pattern to an existing reference card. See method/reuse.md for data schema. Freezes hashes; does not grant approval.', annotations=WRITES)
    def design_record_pattern(card: str, data: dict) -> str:
        return _guard(lambda: library.record(project(), card, data))

    @server.tool(
        description="Check the design bookkeeping: kernel files current and unedited, reference cards "
        "whole and indexed, screen specs on the screen map, every owner remark tagged ui logged with where it landed.",
        annotations=READ_ONLY,
    )
    def design_check() -> str:
        def call():
            problems = check_mod.check_project(project())
            result = "\n".join("- %s" % p for p in problems) if problems else "design-brief: ok"
            try:
                notes = library.health(project())
            except DesignBriefError:
                notes = []
            return '\n'.join([result] + ['? ' + note for note in notes])
        return _guard(call)

    @server.tool(
        description="Log an owner remark about the design. Writes the capture entry (unless `tag` names an "
        "existing one) and the feedback-log row. `kind`: %s. `landed` is the link or path where the remark "
        "was landed; land it first." % ", ".join(records.KINDS),
        annotations=WRITES,
    )
    def design_remark(title: str, kind: str, landed: str = "", quote: str = "", tag: str = "", screen: str = "") -> str:
        return _guard(lambda: records.remark(project(), title, kind, landed=landed, quote=quote, tag=tag, screen=screen))

    @server.tool(
        description="What arithmetic can judge, with no model. `mode` contrast: the ratio of color `a` laid over "
        "color `b`. `mode` css: every color/background pair the stylesheet at path `a` states. `mode` page: the "
        "page at URL or file `a` in a browser at `widths` (CSS px, comma-separated): sideways scroll, tap targets, "
        "contrast, names; needs the browser extra. Paths are from the project root. Lines starting `-` are "
        "findings; lines starting `?` could not be judged.",
        annotations=READS_PAGES,
    )
    def design_scan(mode: str, a: str, b: str = "", widths: str = "", channel: str = "chrome") -> str:
        def call():
            if mode == "contrast":
                return scan_mod.ratio_report(a, b)
            if mode == "css":
                path = root / a
                if not a or not path.is_file():
                    raise DesignBriefError("no such stylesheet: %s" % (a or "(none given)"))
                return scan_mod.lines(*scan_mod.stylesheet_report(path), a)
            if mode == "page":
                report = scan_mod.page_report(scan_mod.target_url(a, root), scan_mod.parse_widths(widths), channel or "chrome")
                return scan_mod.lines(*report, a)
            raise DesignBriefError("mode is contrast, css or page")
        return _guard(call)

    @server.tool(
        description="Write a reference card (one idea taken from another product) with the next number, and "
        "its index row. `seen`: first-hand or second-hand; `verdict`: take, adapt, reject or parked. "
        "Returns the card's path; fill its sections next.",
        annotations=WRITES,
    )
    def design_card(
        source: str, idea: str, problem: str = "", asked: str = "", seen: str = "second-hand",
        verdict: str = "parked", target: str = "", evidence: str = "",
    ) -> str:
        return _guard(lambda: records.card(
            project(), source, idea, problem=problem, asked=asked, seen=seen,
            verdict=verdict, target=target, evidence=evidence,
        ))

    @server.tool(
        description="Write a screen spec from the template and its row on the screen map. Returns the spec's path.",
        annotations=WRITES,
    )
    def design_screen(name: str, purpose: str = "") -> str:
        return _guard(lambda: records.screen(project(), name, purpose))

    @server.tool(
        description="Send a lesson that would hold in any project to the kernel's inbox, for its owner to "
        "review. `layer`: method, or a pack (%s). Say what went wrong and what to do instead; anything that "
        "names this project, its paths or its tags is refused." % ", ".join(available_packs()),
        annotations=WRITES,
    )
    def design_learn(lesson: str, layer: str) -> str:
        return _guard(lambda: learn_mod.learn(project(), lesson, layer))

    @server.tool(
        description="What `design-brief upgrade` would change in this project's kernel files (method, packs, skills). Writes nothing.",
        annotations=READ_ONLY,
    )
    def design_upgrade_check() -> str:
        def call():
            result = install.sync(project(), write=False)
            return "\n".join(result.lines()) or "kernel files are current"
        return _guard(call)

    return server


def run(root: Path) -> None:
    build_server(root).run("stdio")
