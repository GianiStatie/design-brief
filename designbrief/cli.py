"""The command line: `design-brief <command>`."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__, check as check_mod, context as context_mod, install, learn as learn_mod, records, scan as scan_mod
from .project import DesignBriefError, Project, available_packs, find_root
from . import library


def _root(args) -> Path:
    return Path(args.root).resolve() if args.root else find_root(Path.cwd())


def _project(args) -> Project:
    return Project.load(_root(args))


def cmd_init(args) -> int:
    packs = [pack.strip() for pack in (args.packs or "").split(",") if pack.strip()]
    project, written, result = install.init(_root(args), packs, args.design_dir, args.docs_root)
    print("design-brief %s in %s (packs: %s)" % (__version__, project.root, ", ".join(project.packs) or "none"))
    for rel in written:
        print("  started: %s" % rel)
    print("\n".join(result.lines()))
    if result.edited:
        print("Files left alone are the project's own or were edited here; `upgrade --force` replaces them.")
    return 0


def cmd_upgrade(args) -> int:
    project = _project(args)
    result = install.sync(project, write=not args.check, force=args.force)
    if not result.stale and not result.edited:
        print("kernel files are current (%s)" % __version__)
        return 0
    print("\n".join(result.lines()))
    if args.check:
        print("nothing written; run without --check to apply")
        return 1 if result.stale else 0
    return 0


def cmd_context(args) -> int:
    print(context_mod.context(_project(args), " ".join(args.task), args.limit))
    return 0


def cmd_library(args) -> int:
    project = _project(args)
    task = ' '.join(args.task)
    print(library.packet(project, task, args.limit))
    if args.html:
        path = library.local(project, args.html)
        if path.suffix.lower() != '.html' or path.exists():
            raise DesignBriefError('choose a new .html output path; existing evidence is never overwritten')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(library.render_html(project, task, args.limit), encoding='utf-8')
        print('Visual pack: %s' % path)
    return 0


def cmd_record_pattern(args) -> int:
    project = _project(args)
    try:
        data = json.loads(library.local(project, args.data).read_text(encoding='utf-8'))
    except (OSError, ValueError) as error:
        raise DesignBriefError('cannot read pattern data: %s' % error)
    print(library.record(project, args.card, data))
    return 0


def cmd_affected(args) -> int:
    print(library.affected(_project(args), args.paths))
    return 0


def cmd_remark(args) -> int:
    print(records.remark(
        _project(args), args.title, args.kind, landed=args.landed, quote=args.quote,
        tag=args.tag, screen=args.screen,
    ))
    return 0


def cmd_card(args) -> int:
    print(records.card(
        _project(args), args.source, args.idea, problem=args.problem, asked=args.asked,
        seen=args.seen, verdict=args.verdict, target=args.target, evidence=args.evidence,
    ))
    return 0


def cmd_screen(args) -> int:
    print(records.screen(_project(args), " ".join(args.name), args.purpose))
    return 0


def cmd_scan(args) -> int:
    if args.kind == "contrast":
        return scan_mod.run_contrast(args.fg, args.ground)
    if args.kind == "css":
        return scan_mod.run_css(args.files)
    if args.kind == "godot":
        return scan_mod.run_godot(args.dir or _root(args), sum(args.ground, []), args.font_sizes,
                                  args.pixel, args.max_overrides)
    return scan_mod.run_page(args.target, args.widths, args.channel)


def cmd_check(args) -> int:
    if args.kernel:
        home = learn_mod.kernel_home()
        problems = check_mod.check_kernel(inbox=(home / "inbox") if home else None)
    else:
        problems = check_mod.check_project(_project(args))
        for note in check_mod.open_records(_project(args)) + check_mod.open_specs(_project(args)):
            print("? %s" % note)
        try:
            for note in library.health(_project(args)):
                print('? %s' % note)
        except DesignBriefError:
            pass  # Malformed records are already reported as check failures.
    for problem in problems:
        print("- %s" % problem)
    print("%d problem(s)" % len(problems) if problems else "design-brief: ok")
    return 1 if problems else 0


def cmd_learn(args) -> int:
    print(learn_mod.learn(_project(args), " ".join(args.lesson), args.layer))
    return 0


def cmd_inbox(args) -> int:
    print(learn_mod.inbox())
    return 0


def cmd_serve(args) -> int:
    try:
        from . import serve
    except ImportError:
        print("the server needs the MCP library: install `design-brief[mcp]`", file=sys.stderr)
        return 2
    serve.run(_root(args))
    return 0


def cmd_connect(args) -> int:
    root = _root(args)
    print("Claude Code, from %s:" % root)
    print("  claude mcp add --scope project design-brief -- design-brief serve --root %s" % root)
    print("OpenCode, in opencode.json under \"mcp\":")
    print('  "design-brief": {"type": "local", "command": ["design-brief", "serve", "--root", "%s"]}' % root)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="design-brief", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--root", help="the project (default: found from the current folder)")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="set a project up: settings, starting docs, the method, packs and skills")
    p.add_argument("--packs", help="comma-separated, from: %s" % ", ".join(available_packs()))
    p.add_argument("--design-dir", default="", help="where the design docs go (default: <docs-root>/design)")
    p.add_argument("--docs-root", default="", help="the docs folder wikilinks start from (default: docs)")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("upgrade", help="refresh the kernel's files in the project")
    p.add_argument("--check", action="store_true", help="say what would change, write nothing")
    p.add_argument("--force", action="store_true", help="replace kernel files edited in the project")
    p.set_defaults(func=cmd_upgrade)

    p = sub.add_parser("context", help="what bears on a design task: pillars, rules, specs, cards")
    p.add_argument("task", nargs="+")
    p.add_argument("--limit", type=int, default=8)
    p.set_defaults(func=cmd_context)

    p = sub.add_parser('library', help='retrieve scoped visual patterns by problem, optionally as a self-contained image pack')
    p.add_argument('task', nargs='+')
    p.add_argument('--limit', type=int, default=3)
    p.add_argument('--html', default='', help='new project-relative .html output path')
    p.set_defaults(func=cmd_library)

    p = sub.add_parser('record-pattern', help='append a versioned pattern to an existing reference card and freeze file hashes')
    p.add_argument('card')
    p.add_argument('--data', required=True, help='project-relative JSON file; schema in method/reuse.md')
    p.set_defaults(func=cmd_record_pattern)

    p = sub.add_parser('affected', help='find references and consumers needing revalidation after shared changes')
    p.add_argument('paths', nargs='+')
    p.set_defaults(func=cmd_affected)

    p = sub.add_parser("remark", help="log an owner remark: the capture entry and the feedback-log row")
    p.add_argument("--title", required=True, help="the remark in a few words")
    p.add_argument("--kind", required=True, help=", ".join(records.KINDS))
    p.add_argument("--quote", default="", help="the owner's words, exactly")
    p.add_argument("--tag", default="", help="the capture tag, when the entry exists already")
    p.add_argument("--landed", default="", help="where it landed: a link or a path")
    p.add_argument("--screen", default="")
    p.set_defaults(func=cmd_remark)

    p = sub.add_parser("card", help="write a reference card and its index row")
    p.add_argument("--source", required=True, help="Product — the screen or feature")
    p.add_argument("--idea", required=True)
    p.add_argument("--problem", default="")
    p.add_argument("--asked", default="", help="the owner's words, or the capture tag")
    p.add_argument("--seen", default="second-hand", choices=records.SEEN)
    p.add_argument("--verdict", default="parked", choices=records.VERDICTS)
    p.add_argument("--target", default="")
    p.add_argument("--evidence", default="")
    p.set_defaults(func=cmd_card)

    p = sub.add_parser("screen", help="write a screen spec and its row on the screen map")
    p.add_argument("name", nargs="+")
    p.add_argument("--purpose", default="")
    p.set_defaults(func=cmd_screen)

    p = sub.add_parser("scan", help="what arithmetic can judge: contrast, tap targets, text, overflow")
    p.set_defaults(func=cmd_scan)
    kinds = p.add_subparsers(dest="kind", required=True)
    k = kinds.add_parser("contrast", help="the ratio of two colors, the first laid over the second")
    k.add_argument("fg")
    k.add_argument("ground")
    k = kinds.add_parser("css", help="every color/background pair a stylesheet states")
    k.add_argument("files", nargs="+")
    k = kinds.add_parser("godot", help="a Godot project's scenes and themes, read as text; needs no engine")
    k.add_argument("dir", nargs="?", default="", help="the folder to read (default: the project)")
    k.add_argument("--ground", action="append", nargs="+", default=[], metavar="COLOR",
                   help="a color text sits on; several may follow")
    k.add_argument("--font-sizes", default="", help="the sizes text may have, comma-separated")
    k.add_argument("--pixel", action="store_true", help="pixel art: hold scaling to whole numbers")
    k.add_argument("--max-overrides", type=int, default=None, help="the most `theme_override_*` lines allowed")
    k = kinds.add_parser("page", help="a page in a browser, at several widths; needs design-brief[browser]")
    k.add_argument("target", help="a URL, or an HTML file")
    k.add_argument("--widths", default="", help="CSS px, comma-separated (default: 375,390,1280)")
    k.add_argument("--channel", default="chrome", help="the browser to drive: chrome, msedge, chromium")

    p = sub.add_parser("check", help="is the design bookkeeping still true?")
    p.add_argument("--kernel", action="store_true", help="check the kernel itself: packs against principles, the inbox")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("learn", help="send a lesson to the kernel's inbox, with nothing of the project in it")
    p.add_argument("--layer", required=True, help="method, or a pack: %s" % ", ".join(available_packs()))
    p.add_argument("lesson", nargs="+")
    p.set_defaults(func=cmd_learn)

    sub.add_parser("inbox", help="the lessons waiting in the kernel").set_defaults(func=cmd_inbox)
    sub.add_parser("serve", help="the MCP server for this project, over stdio").set_defaults(func=cmd_serve)
    sub.add_parser("connect", help="print how to register the server with a client").set_defaults(func=cmd_connect)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except DesignBriefError as error:
        print("design-brief: %s" % error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
