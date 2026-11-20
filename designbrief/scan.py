"""`scan`: what arithmetic can judge, with no model and no browser needed for the core.

The core reads colors and sizes and answers the thresholds a screen is held
to. Standard library only, so it runs anywhere and keeps running. The page
pass drives a browser through the optional `browser` extra.

What it cannot read it names as "not checked"; it never guesses.

Exit codes: 0 no findings, 1 findings, 2 could not run. `contrast` prints a
ratio and its verdicts and exits 0 whenever both colors could be read.
"""
from __future__ import annotations

import colorsys
import os
import re
import sys
from pathlib import Path

from .project import DesignBriefError

TEXT_RATIO = 4.5      # WCAG 1.4.3, body text
LARGE_RATIO = 3.0     # 24px, or 18.66px bold
AAA_RATIO = 7.0
TARGET_SIZE = 44.0    # the web pack's tap target (W-04), CSS px
TOUCH_WIDTH = 600     # tap targets are judged at widths a phone has
DEFAULT_WIDTHS = (375, 390, 1280)
ROOT_PX = 16.0

# The limits of reading CSS as text: no cascade, no inheritance, no computed
# values. A pair is judged from one declaration block's own words.
COMMENT = re.compile(r"/\*.*?\*/", re.S)
BLOCK = re.compile(r"([^{}]+)\{([^{}]*)\}")
DECL = re.compile(r"(-?-?[\w-]+)\s*:\s*([^;{}]+)")
VAR = re.compile(r"var\(\s*(--[\w-]+)\s*(?:,\s*([^()]+?))?\s*\)")
HEX_VALUE = re.compile(r"^#([0-9a-f]+)$", re.I)
FUNCTION = re.compile(r"^(rgba?|hsla?)\(\s*([^()]+?)\s*\)$", re.I)
NUMBER = re.compile(r"[+-]?(?:\d+\.?\d*|\.\d+)")
# A color written out: a hex, or a color function with its arguments.
COLOR_TOKEN = re.compile(
    r"#[0-9a-f]+\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color|color-mix)\((?:[^()]|\([^()]*\))*\)", re.I)
ANY_FUNCTION = re.compile(r"[\w-]+\((?:[^()]|\([^()]*\))*\)")
WORD = re.compile(r"(?<![\w#.-])[a-z][a-z-]*(?![\w(-])", re.I)
FONT_SIZE = re.compile(r"(?<![\w-])font-size\s*:\s*([\d.]+)(px|rem|pt)(?![\w%])")
FONT_WEIGHT = re.compile(r"(?<![\w-])font-weight\s*:\s*(\d+|bold\w*)")
NAMED = {
    "black": "000000", "silver": "c0c0c0", "gray": "808080", "grey": "808080", "white": "ffffff",
    "maroon": "800000", "red": "ff0000", "purple": "800080", "fuchsia": "ff00ff", "magenta": "ff00ff",
    "green": "008000", "lime": "00ff00", "olive": "808000", "yellow": "ffff00", "navy": "000080",
    "blue": "0000ff", "teal": "008080", "aqua": "00ffff", "cyan": "00ffff", "orange": "ffa500",
}
NOT_A_COLOR = {"inherit", "initial", "unset", "revert", "revert-layer", "currentcolor", "none"}
BACKGROUND_WORDS = NOT_A_COLOR | {
    "repeat", "no-repeat", "repeat-x", "repeat-y", "space", "round", "scroll", "fixed", "local",
    "center", "top", "bottom", "left", "right", "cover", "contain", "auto",
    "border-box", "padding-box", "content-box", "important",
}
# How a stylesheet is typed: what the web pack asks that the file's own words show.
ALLOW = re.compile(r"design-brief:\s*allow\s+(W-\d+)\b\W*\w")
KEYFRAMES = re.compile(r"^@(?:-webkit-)?keyframes\s+([\w-]+)", re.I)
IDENT = re.compile(r"(?<![\w-])[a-z][a-z-]*(?![\w(-])", re.I)
HOVER_QUERY = re.compile(r"\(\s*hover\s*:\s*hover\s*\)", re.I)
FINE_QUERY = re.compile(r"\(\s*pointer\s*:\s*fine\s*\)", re.I)
MOTION_OK = re.compile(r"prefers-reduced-motion\s*:\s*no-preference", re.I)
MOTION_OFF = re.compile(r"prefers-reduced-motion\s*:\s*reduce", re.I)
PX_SIZE = re.compile(r"(?<![\w.-])(\d*\.?\d+)px\b", re.I)
A_TIME = re.compile(r"(?<![\w.-])\d*\.?\d+m?s\b", re.I)
# What moving is made of. A fade of opacity or color is not motion.
MOVES = {
    "transform", "translate", "scale", "rotate", "top", "right", "bottom", "left", "inset",
    "width", "height", "margin", "margin-top", "margin-right", "margin-bottom", "margin-left",
    "background-position", "stroke-dashoffset", "offset-distance",
}
EASINGS = {"ease", "linear", "ease-in", "ease-out", "ease-in-out", "step-start", "step-end"}
KEYWORDS = {"none", "initial", "inherit", "unset", "revert", "revert-layer", "normal", "allow-discrete"}
PAGE_WIDE = {"*", "html", "body", ":root"}

HOST = re.compile(r"^(localhost|\d{1,3}(?:\.\d{1,3}){3}|[\w.-]+(?=:\d))(:\d+)?(/.*)?$")


def _unit(value: float) -> float:
    return max(0.0, min(1.0, value))


def _alpha(text: str) -> float:
    text = text.strip()
    return _unit(float(text[:-1]) / 100 if text.endswith("%") else float(text))


def parse_color(text: str):
    """(r, g, b, a) in 0..1 from a hex, rgb(), hsl() or one of the basic names; else None."""
    word = text.strip().strip("'\"").lower()
    if word == "transparent":
        return (0.0, 0.0, 0.0, 0.0)
    if word in NAMED:
        word = "#" + NAMED[word]
    match = HEX_VALUE.match(word)
    if match:
        digits = match.group(1)
        if len(digits) in (3, 4):
            digits = "".join(ch * 2 for ch in digits)
        if len(digits) not in (6, 8):
            return None
        values = [int(digits[i:i + 2], 16) / 255 for i in range(0, len(digits), 2)]
        return tuple(values[:3]) + (values[3] if len(values) == 4 else 1.0,)
    match = FUNCTION.match(word)
    if not match:
        return None
    # rgb(0 0 0 / 0.5) puts the alpha behind a slash; rgba(0, 0, 0, 0.5) carries it fourth.
    kind, inner = match.group(1), match.group(2)
    try:
        alpha = 1.0
        if "/" in inner:
            inner, tail = inner.split("/", 1)
            alpha = _alpha(tail)
        tokens = [token for token in re.split(r"[\s,]+", inner.strip()) if token]
        if len(tokens) == 4:
            alpha = _alpha(tokens.pop())
        if len(tokens) != 3:
            return None
        if kind.startswith("hsl"):
            hue = float(re.sub(r"deg$", "", tokens[0])) % 360 / 360
            sat, light = (_unit(float(token.rstrip("%")) / 100) for token in tokens[1:])
            return colorsys.hls_to_rgb(hue, light, sat) + (alpha,)
        return tuple(
            _unit(float(token[:-1]) / 100 if token.endswith("%") else float(token) / 255) for token in tokens
        ) + (alpha,)
    except ValueError:
        return None


def over(color, ground):
    """A color with alpha, composited over what is painted under it."""
    alpha = color[3]
    if alpha >= 1.0:
        return color[:3]
    return tuple(c * alpha + g * (1 - alpha) for c, g in zip(color[:3], ground[:3]))


def luminance(rgb) -> float:
    def channel(value: float) -> float:
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg, ground) -> float:
    lighter = max(luminance(fg), luminance(ground))
    darker = min(luminance(fg), luminance(ground))
    return (lighter + 0.05) / (darker + 0.05)


def text_threshold(size_px: float, bold: bool) -> float:
    """Body text 4.5:1; large text (24px, or 18.66px bold) 3:1."""
    return LARGE_RATIO if size_px >= 24.0 or (bold and size_px >= 18.66) else TEXT_RATIO


def text_threshold_of(block: str, root_px: float = ROOT_PX) -> float:
    """The ratio a block's own font-size and weight ask for.

    Only px, rem and pt give a size; anything else (%, em, a variable) is
    held to the body-text ratio, the stricter one.
    """
    size = ROOT_PX
    match = FONT_SIZE.search(block)
    if match:
        size = float(match.group(1)) * {"px": 1.0, "rem": root_px, "pt": 4 / 3}[match.group(2)]
    weight = FONT_WEIGHT.search(block)
    bold = bool(weight and (weight.group(1).startswith("bold") or (weight.group(1).isdigit() and int(weight.group(1)) >= 700)))
    return text_threshold(size, bold)


def _color_words(prop: str, value: str) -> list[str]:
    """The colors a declaration's value states, readable or not."""
    value = re.sub(r"!\s*important", "", value).strip()
    if prop != "background":
        return [] if not value or value.lower() in NOT_A_COLOR else [value]
    value = re.sub(r"url\([^)]*\)", " ", value)
    found = COLOR_TOKEN.findall(value)
    rest = ANY_FUNCTION.sub(" ", COLOR_TOKEN.sub(" ", value))
    found += [word for word in WORD.findall(rest) if word.lower() not in BACKGROUND_WORDS]
    return found


def css_pairs(path: Path) -> list[dict]:
    """Every color/background pair the file states, with its selector.

    A pair has a `ratio` and the ratio it `need`s, or a `note` saying why it
    could not be judged.
    """
    text = COMMENT.sub("", Path(path).read_text(encoding="utf-8", errors="replace"))
    blocks = [(selector.strip(), body, dict((prop.strip().lower(), value.strip()) for prop, value in DECL.findall(body)))
              for selector, body in BLOCK.findall(text)]
    # Custom properties are read from the whole file first: one may be set below its use.
    known = {prop: value for _, _, decls in blocks for prop, value in decls.items() if prop.startswith("--")}

    def resolve(value: str, depth: int = 0) -> str:
        def fill(match):
            found = known.get(match.group(1).lower(), (match.group(2) or "").strip())
            return resolve(found, depth + 1) if found and depth < 8 else (found or match.group(0))
        return VAR.sub(fill, value)

    pairs: list[dict] = []
    for selector, body, decls in blocks:
        colors = _color_words("color", resolve(decls["color"])) if "color" in decls else []
        grounds = [word for prop in ("background", "background-color") if prop in decls
                   for word in _color_words(prop, resolve(decls[prop]))]
        if not colors or not grounds:
            continue
        need = text_threshold_of(body)
        for fg in colors:
            front = parse_color(fg)
            for ground in grounds:
                back = parse_color(ground)
                pair = {"selector": selector, "fg": fg, "ground": ground, "ratio": None, "need": need, "note": ""}
                if front is None or back is None:
                    unread = fg if front is None else ground
                    pair["note"] = ("%s is not set in this file" % unread if VAR.search(unread)
                                    else "%s is not a color this reads" % unread)
                elif back[3] < 1.0:
                    pair["note"] = "the ground lets through what is under it, which this block does not say"
                else:
                    pair["ratio"] = round(contrast(over(front, back), back[:3]), 3)
                pairs.append(pair)
    return pairs


def css_report(path: Path) -> tuple[list[str], list[str]]:
    """A stylesheet's findings, and the pairs it could not judge."""
    findings, unchecked = [], []
    for pair in css_pairs(path):
        where = "%s: %s on %s" % (pair["selector"], pair["fg"], pair["ground"])
        if pair["ratio"] is None:
            unchecked.append("%s — %s" % (where, pair["note"]))
        elif pair["ratio"] < pair["need"]:
            findings.append("%s is %.2f:1, needs %.1f" % (where, pair["ratio"], pair["need"]))
    return findings, unchecked


def css_findings(path: Path) -> list[str]:
    return css_report(path)[0]


def css_rules(text: str) -> tuple[list[dict], list[tuple[int, int, str]]]:
    """Every rule of a stylesheet with what is around it, and the file's waivers.

    A rule has its `prelude` (a selector, or an at-rule's own words), its
    `parent`, the `line` it opens on and the one it `end`s on, and its own
    declarations as (property, value, line). A waiver is a comment,
    `design-brief: allow W-NN` and then the reason, as (first line, last
    line, id); without a reason it is not one.
    """
    line_at = lambda pos: text.count("\n", 0, pos) + 1
    waivers = [(line_at(comment.start()), line_at(comment.end()), allow.group(1))
               for comment in COMMENT.finditer(text) for allow in [ALLOW.search(comment.group(0)[2:-2])] if allow]
    text = COMMENT.sub(lambda comment: re.sub(r"[^\n]", " ", comment.group(0)), text)
    rules, stack, start, parens, quote = [], [], 0, 0, ""
    for pos, char in enumerate(text):
        if quote:
            quote = "" if char == quote else quote
        elif char in "'\"":
            quote = char
        elif char == "(":
            parens += 1
        elif char == ")":
            parens = max(0, parens - 1)
        elif parens == 0 and char in "{;}":
            piece = text[start:pos]
            at = line_at(start + len(piece) - len(piece.lstrip()))
            if char == "{":
                stack.append({"prelude": " ".join(piece.split()), "line": at, "end": at, "decls": [],
                              "parent": stack[-1] if stack else None})
            else:
                decl = DECL.match(piece.strip())
                if stack and decl:
                    value = re.sub(r"!\s*important", "", decl.group(2))
                    stack[-1]["decls"].append((decl.group(1).lower(), " ".join(value.split()), at))
                if char == "}" and stack:
                    rule = stack.pop()
                    rule["end"] = line_at(pos)
                    rules.append(rule)
            start = pos + 1
    return sorted(rules, key=lambda rule: rule["line"]), waivers


def _around(rule: dict) -> list[dict]:
    out = []
    while rule["parent"]:
        rule = rule["parent"]
        out.append(rule)
    return out


def _selector(rule: dict) -> str:
    """A rule's selector with the selectors it is nested in, outermost first."""
    chain = [r["prelude"] for r in [rule] + _around(rule) if not r["prelude"].startswith("@")]
    out = ""
    for part in reversed(chain):
        out = part.replace("&", out) if "&" in part else (out + " " + part).strip()
    return out


def _split(text: str) -> list[str]:
    """A list split at its commas, leaving alone the ones inside brackets."""
    parts, depth, start = [], 0, 0
    for pos, char in enumerate(text):
        depth += (char == "(") - (char == ")")
        if char == "," and depth <= 0:
            parts.append(text[start:pos].strip())
            start = pos + 1
    return [part for part in parts + [text[start:].strip()] if part]


def css_technique(path: Path) -> tuple[list[str], list[str]]:
    """How a stylesheet is typed, against the web pack: findings, and what could not be judged.

    Hover and its query (W-15), motion and its query (W-06), the outline
    (W-05), `transition: all` and `ease-in` (W-16), text in px (W-07), a tap
    highlight taken off with no press state (W-15). Read from the words of
    the file: nothing here knows which rule wins on an element.
    """
    rules, waivers = css_rules(Path(path).read_text(encoding="utf-8", errors="replace"))
    frames: dict[str, set] = {}
    styled = []
    for rule in rules:
        named = [KEYFRAMES.match(r["prelude"]) for r in _around(rule)]
        if any(named):
            frames.setdefault(next(m for m in named if m).group(1).lower(), set()).update(p for p, _, _ in rule["decls"])
        elif not rule["prelude"].startswith("@"):
            styled.append(rule)
    pressed = [part.lower().replace(":active", "") for rule in styled
               for part in _split(_selector(rule)) if ":active" in part.lower()]
    found: list[tuple[int, str]] = []
    unchecked: list[str] = []

    for rule in styled:
        selector = _selector(rule)
        around = " ".join(r["prelude"] for r in _around(rule) if r["prelude"].startswith("@"))
        still = bool(MOTION_OK.search(around) or MOTION_OFF.search(around))

        def find(rule_id: str, line: int, text: str, rule=rule, selector=selector):
            if not any(wid == rule_id and last >= rule["line"] - 1 and first <= rule["end"]
                       for first, last, wid in waivers):
                found.append((line, "line %d: %s %s (%s)" % (line, selector, text, rule_id)))

        if ":hover" in rule["prelude"].lower() and not (HOVER_QUERY.search(around) and FINE_QUERY.search(around)):
            find("W-15", rule["line"], "is outside `@media (hover: hover) and (pointer: fine)`")
        for prop, value, line in rule["decls"]:
            low = value.lower()
            words = [word.lower() for word in IDENT.findall(low)]
            if prop in ("animation", "animation-name") and not still and low not in KEYWORDS:
                known = [name for name in frames if name in words]
                moving = sorted(set().union(*(frames[name] for name in known)) & MOVES) if known else []
                if moving:
                    find("W-06", line, "animates %s outside `prefers-reduced-motion: no-preference`" % ", ".join(moving))
                elif not known:
                    unchecked.append("line %d: %s runs `%s: %s`, whose keyframes are not in this file"
                                     % (line, selector, prop, value))
            if prop in ("transition", "transition-property"):
                moving = sorted(set(words) & MOVES)
                if moving and not still:
                    find("W-06", line, "moves %s in a transition outside `prefers-reduced-motion: no-preference`"
                         % ", ".join(moving))
                if "all" in words:
                    find("W-16", line, "has `transition: all`; name the properties")
                elif prop == "transition" and any(
                        A_TIME.search(part) and "var(" not in part
                        and not set(IDENT.findall(part)) - EASINGS - KEYWORDS for part in _split(low)):
                    find("W-16", line, "has a transition that names no property, which is `all`")
            if prop in ("transition", "animation", "transition-timing-function", "animation-timing-function") \
                    and "ease-in" in words:
                find("W-16", line, "eases in, which starts slow and reads as lag")
            if ":not(:focus-visible)" not in selector.lower() and (
                    (prop == "outline" and low.split()[:1] in (["none"], ["0"], ["0px"]))
                    or (prop == "outline-style" and low == "none") or (prop == "outline-width" and low in ("0", "0px"))):
                find("W-05", line, "has `%s: %s`; a focus shown another way keeps `outline: 2px solid transparent`"
                     % (prop, value))
            if prop == "font-size":
                sizes = [size for size in PX_SIZE.findall(low) if float(size) > 0]
                if sizes:
                    find("W-07", line, "sizes text in px (`%s`); rem follows the size the reader set" % value)
            if prop == "-webkit-tap-highlight-color" and (parse_color(low) or (1,) * 4)[3] == 0:
                for part in _split(selector):
                    if part.lower() in PAGE_WIDE:
                        unchecked.append("line %d: %s takes the tap highlight off for the whole page; every control "
                                         "that is pressed needs an `:active` state, which this cannot list"
                                         % (line, part))
                    elif not any(part.lower() in other for other in pressed):
                        find("W-15", line, "takes the tap highlight off and has no `:active` state", selector=part)
    return [text for _, text in sorted(found, key=lambda pair: pair[0])], unchecked


def stylesheet_report(path: Path) -> tuple[list[str], list[str]]:
    """Everything `scan css` says of one file: its color pairs, then how it is typed."""
    pairs, technique = css_report(path), css_technique(path)
    return pairs[0] + technique[0], pairs[1] + technique[1]


# --- a Godot project, read as text -------------------------------------------

# The limits of reading scenes and themes as text: no theme inheritance, no
# type variations resolved, no node's real ground. A value is judged from its
# own line; the ground a text sits on is the one the caller names.
GD_SKIP = {".godot", "addons"}
GD_LINE = re.compile(r"^([\w/.]+)\s*=\s*(.+?)\s*$")
GD_COLOR = re.compile(r"^Color\(\s*([^()]+?)\s*\)$")
GD_VECTOR = re.compile(r"^Vector2\(\s*([^(),]+),\s*([^(),]+)\)$")
GD_TEXT_COLOR = re.compile(r"(?:^|colors/)font_(?:\w+_)?color$")
GD_NOT_TEXT = ("font_outline_color", "font_shadow_color")
GD_FONT_SIZE = re.compile(r"(?:^|/)(?:font_sizes/\w+|\w*font_size)$")
GD_SPACING = re.compile(r"(?:^|/)(?:theme_override_)?constants/(?:\w*separation|margin_\w+)$")
GD_WHOLE = re.compile(r"^-?\d+$")
GD_INTEGER_SCALE = re.compile(r'^window/stretch/scale_mode\s*=\s*"integer"', re.M)


def godot_files(base: Path) -> list[Path]:
    """Every scene, resource and project file under a folder, the engine's cache and add-ons left out."""
    found = []
    for folder, folders, names in os.walk(base):
        folders[:] = sorted(name for name in folders if name not in GD_SKIP)
        found += [Path(folder) / name for name in sorted(names)
                  if name.endswith((".tscn", ".tres")) or name == "project.godot"]
    return found


def godot_color(value: str):
    """(r, g, b, a) from `Color(r, g, b, a)` written as floats; else None."""
    match = GD_COLOR.match(value)
    try:
        parts = [_unit(float(part)) for part in match.group(1).split(",")] if match else []
    except ValueError:
        return None
    return tuple(parts + [1.0])[:4] if len(parts) in (3, 4) else None


def parse_sizes(text) -> list[int]:
    try:
        sizes = [int(part) for part in re.split(r"[,\s]+", str(text).strip()) if part]
    except ValueError:
        sizes = []
    if not sizes or min(sizes) <= 0:
        raise DesignBriefError("font sizes are whole numbers, comma-separated: %s" % text)
    return sizes


def godot_report(base: Path, grounds=(), font_sizes=None, pixel: bool = False,
                 max_overrides=None) -> tuple[list[str], list[str]]:
    """What a Godot project's scenes and themes state, against the godot and pixel-art packs.

    Text contrast on each ground given (M-12), font sizes (M-12, P-04),
    `theme_override_*` lines (G-10), negative spacing (G-09) and, when the
    project is pixel art, whole-number scaling (P-01).
    """
    backs = []
    for ground in grounds:
        back = parse_color(ground)
        if back is None:
            raise DesignBriefError("%s is not a color this reads: use a hex, rgb(), hsl() or a basic name" % ground)
        if back[3] < 1.0:
            raise DesignBriefError("the ground %s is not opaque: give the color that ends up painted" % ground)
        backs.append((ground, back[:3]))
    findings, unchecked = [], []
    colors = disabled = 0
    all_sizes: set[int] = set()
    overrides: dict[str, int] = {}
    projects = []
    size_rule = "P-04" if pixel else "M-12"
    for path in godot_files(base):
        rel = path.relative_to(base).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        if path.name == "project.godot":
            projects.append(rel)
            if pixel and not GD_INTEGER_SCALE.search(text):
                findings.append('%s: no `window/stretch/scale_mode="integer"`; the canvas scales by a fraction (P-01)' % rel)
            continue
        sizes: dict[int, int] = {}
        in_node = False
        for number, line in enumerate(text.splitlines(), 1):
            if line.startswith("["):
                in_node = line.startswith("[node ")
                continue
            match = GD_LINE.match(line)
            if not match:
                continue
            key, value = match.groups()
            where, name = "%s:%d: %s" % (rel, number, key), key.rsplit("/", 1)[-1]
            if key.startswith("theme_override_"):
                overrides[rel] = overrides.get(rel, 0) + 1
            if GD_TEXT_COLOR.search(key) and name not in GD_NOT_TEXT:
                front = godot_color(value)
                if name == "font_disabled_color":
                    disabled += 1
                elif front is None:
                    unchecked.append("%s — %s is not a color this reads" % (where, value))
                else:
                    colors += 1
                    for ground, back in backs:
                        ratio = contrast(over(front, back), back)
                        if ratio < TEXT_RATIO:
                            findings.append("%s %s is %.2f:1 on %s, needs %.1f (M-12)"
                                            % (where, value, ratio, ground, TEXT_RATIO))
            elif GD_FONT_SIZE.search(key) and GD_WHOLE.match(value):
                size = int(value)
                sizes.setdefault(size, number)
                if font_sizes is not None and size not in font_sizes:
                    findings.append("%s is %d, not one of %s (%s)"
                                    % (where, size, ", ".join(map(str, font_sizes)), size_rule))
            elif GD_SPACING.search(key) and GD_WHOLE.match(value) and int(value) < 0:
                findings.append("%s is %s; lay out with containers, not negative spacing (G-09)" % (where, value))
            elif pixel and in_node and key == "scale":
                vector = GD_VECTOR.match(value)
                try:
                    whole = not vector or all(float(part) == int(float(part)) for part in vector.groups())
                except ValueError:
                    whole = True
                if not whole:
                    findings.append("%s is %s; scale by whole numbers (P-01)" % (where, value))
        all_sizes.update(sizes)
        if path.suffix == ".tscn" and len(sizes) > 3:
            findings.append("%s:%d: %d font sizes in one scene (%s); at most three on a screen (M-12)"
                            % (rel, sorted(sizes.values())[3], len(sizes), ", ".join(map(str, sorted(sizes)))))

    total = sum(overrides.values())
    top = ", ".join("%s (%d)" % pair for pair in sorted(overrides.items(), key=lambda pair: (-pair[1], pair[0]))[:5])
    if max_overrides is not None and total > max_overrides:
        findings.append("%d `theme_override_*` line(s), over the %d allowed; most in %s (G-10)"
                        % (total, max_overrides, top))
    elif max_overrides is None and total:
        unchecked.append("%d `theme_override_*` line(s) in %d file(s), most in %s — pass --max-overrides "
                         "to hold the count (G-10)" % (total, len(overrides), top))
    if not backs:
        unchecked.append("contrast of %d text color(s) — pass --ground with the color text sits on" % colors)
    if disabled:
        unchecked.append("%d font_disabled_color(s) skipped: a disabled control is outside the contrast rule" % disabled)
    if font_sizes is None and all_sizes:
        unchecked.append("font sizes %s — pass --font-sizes with the sizes the project allows"
                         % ", ".join(map(str, sorted(all_sizes))))
    if pixel:
        if not projects:
            unchecked.append("no project.godot here, so the stretch mode was not read (P-01)")
        unchecked.append("texture and font `.import` settings (filtering, mipmaps) are not read")
    return findings, unchecked


def lines(findings: list[str], unchecked: list[str], where: str) -> str:
    """Findings as `- `, what was not checked as `? `, then the count."""
    out = ["- %s" % finding for finding in findings] + ["? %s" % note for note in unchecked]
    tail = "%d finding(s)" % len(findings)
    if unchecked:
        tail += ", %d not checked" % len(unchecked)
    return "\n".join(out + ["%s in %s" % (tail, where)])


def ratio_report(fg: str, ground: str) -> str:
    """One pair's ratio and verdicts; the foreground's alpha is laid over the ground."""
    front, back = parse_color(fg), parse_color(ground)
    for word, color in ((fg, front), (ground, back)):
        if color is None:
            raise DesignBriefError("%s is not a color this reads: use a hex, rgb(), hsl() or a basic name" % word)
    if back[3] < 1.0:
        raise DesignBriefError("the ground %s is not opaque: give the color that ends up painted" % ground)
    ratio = contrast(over(front, back), back[:3])
    marks = ", ".join("%s %s" % (label, "ok" if ratio >= need else "FAIL")
                      for need, label in ((TEXT_RATIO, "text 4.5"), (LARGE_RATIO, "large 3.0"), (AAA_RATIO, "AAA 7")))
    return "%.2f:1 (%s)" % (ratio, marks)


def parse_widths(text) -> list[int]:
    if not text:
        return list(DEFAULT_WIDTHS)
    try:
        widths = [int(part) for part in re.split(r"[,\s]+", str(text).strip()) if part]
    except ValueError:
        raise DesignBriefError("widths are whole numbers of CSS px, comma-separated: %s" % text)
    if not widths or min(widths) <= 0:
        raise DesignBriefError("widths are whole numbers of CSS px, comma-separated: %s" % text)
    return widths


def target_url(target: str, base: Path = None) -> str:
    """A URL as given, a file as its file URL, a bare host with http in front."""
    if "://" in target:
        return target
    path = Path(target) if base is None or Path(target).is_absolute() else Path(base) / target
    if path.is_file():
        return path.resolve().as_uri()
    if HOST.match(target):
        return "http://" + target
    raise DesignBriefError("%s is neither a file nor a URL (http://…)" % target)


# --- the page pass -----------------------------------------------------------

PAGE_JS = """
(checkTargets) => {
  const box = (el) => el.getBoundingClientRect();
  const visible = (el) => {
    const r = box(el), s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && parseFloat(s.opacity) > 0;
  };
  const tag = (el) => el.tagName.toLowerCase();
  const name = (el) => tag(el) +
    (el.className && el.className.toString().trim() ? '.' + el.className.toString().trim().split(/\\s+/)[0] : '');
  const said = (el) => {
    const by = (el.getAttribute('aria-labelledby') || '').split(/\\s+/)
      .map(id => { const n = id && document.getElementById(id); return n ? n.textContent : ''; }).join(' ');
    const labels = el.labels ? [...el.labels].map(l => l.textContent).join(' ') : '';
    const pictures = [...el.querySelectorAll('img[alt], svg[aria-label]')]
      .map(p => p.getAttribute('alt') || p.getAttribute('aria-label')).join(' ');
    const value = tag(el) === 'input' && ['submit', 'button', 'reset'].includes(el.type) ? el.value : '';
    return [el.getAttribute('aria-label'), by, labels, el.getAttribute('alt'), el.textContent, pictures,
            value, el.getAttribute('title'), el.getAttribute('placeholder')]
      .map(t => (t || '').trim()).find(t => t) || '';
  };
  const ownText = (el) => [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join(' ').replace(/\\s+/g, ' ').trim();
  const inLine = (el) => tag(el) === 'a' && getComputedStyle(el).display.startsWith('inline') &&
    el.parentElement && ownText(el.parentElement).length > 0;
  const reach = (el) => {
    let r = box(el), w = r.width, h = r.height;
    if (el.labels && ['checkbox', 'radio'].includes(el.type))
      for (const l of el.labels) { const b = box(l); w = Math.max(w, b.width); h = Math.max(h, b.height); }
    return [Math.round(w), Math.round(h)];
  };
  const interactive = [...document.querySelectorAll(
    'button, a[href], input:not([type="hidden"]), select, textarea, [role="button"], [role="tab"], summary')]
    .filter(visible)
    .map(el => { const [w, h] = reach(el); return {
      sel: name(el), what: said(el).slice(0, 30), w, h,
      small: checkTargets && !inLine(el) && (w < checkTargets || h < checkTargets),
      typed: (tag(el) === 'textarea' || (tag(el) === 'input' &&
              !['checkbox', 'radio', 'range', 'file', 'color', 'submit', 'button', 'reset', 'image'].includes(el.type)))
             ? parseFloat(getComputedStyle(el).fontSize) : null,
      unnamed: !said(el) }; });
  const ground = (el) => {
    for (let node = el; node; node = node.parentElement) {
      const s = getComputedStyle(node);
      if (s.backgroundImage && s.backgroundImage !== 'none') return null;
      const m = s.backgroundColor.match(/[\\d.]+/g);
      if (!m) return null;
      const alpha = m.length > 3 ? parseFloat(m[3]) : 1;
      if (alpha === 0) continue;
      return alpha < 1 ? null : s.backgroundColor;
    }
    return 'rgb(255, 255, 255)';
  };
  const texts = [], seen = new Set();
  let unjudged = 0;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    const el = node.parentElement;
    if (!el || seen.has(el) || !node.textContent.trim()) continue;
    if (['script', 'style', 'noscript', 'option'].includes(tag(el)) || !visible(el)) continue;
    seen.add(el);
    const s = getComputedStyle(el), g = ground(el);
    if (g === null) { unjudged += 1; continue; }
    texts.push({ sel: name(el), what: ownText(el).slice(0, 30), color: s.color, ground: g,
                 size: parseFloat(s.fontSize), bold: parseInt(s.fontWeight) >= 700 });
  }
  const imgs = [...document.querySelectorAll('img:not([alt])')].filter(visible).map(name);
  return { scroll: document.documentElement.scrollWidth, inner: window.innerWidth,
           interactive, texts, unjudged, imgs };
}
"""


def page_report(url: str, widths, channel: str = "chrome") -> tuple[list[str], list[str]]:
    """What a browser sees that text cannot: overflow, targets, contrast, names.

    Returns the findings and what could not be judged. Raises when the pass
    could not run: no playwright, no browser, or a page that did not open.
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise DesignBriefError('the page pass needs playwright: install "design-brief[browser]"; '
                               "`scan css` and `scan contrast` need nothing")
    findings, unchecked = [], []
    with sync_playwright() as playwright:
        browser = None
        for attempt in dict.fromkeys((channel, None)):
            try:
                browser = playwright.chromium.launch(channel=attempt)
                break
            except Exception:
                continue
        if browser is None:
            raise DesignBriefError("no browser to drive: install Chrome, or run `playwright install chromium` once")
        try:
            for width in widths:
                head = "%dpx" % width
                page = browser.new_page(viewport={"width": width, "height": 900})
                try:
                    page.goto(url, wait_until="load")
                    try:  # a page that keeps polling never goes quiet; what has loaded is judged
                        page.wait_for_load_state("networkidle", timeout=5000)
                    except Exception:
                        pass
                    data = page.evaluate(PAGE_JS, TARGET_SIZE if width <= TOUCH_WIDTH else 0)
                except Exception as error:
                    raise DesignBriefError("%s did not open: %s" % (url, str(error).splitlines()[0]))
                finally:
                    page.close()
                if data["scroll"] > data["inner"]:
                    findings.append("%s: the page scrolls sideways: %dpx of content in %d" % (head, data["scroll"], data["inner"]))
                for el in data["interactive"]:
                    if el["small"]:
                        findings.append("%s: %s “%s” is %dx%d, needs %d each way"
                                        % (head, el["sel"], el["what"], el["w"], el["h"], int(TARGET_SIZE)))
                    if el["typed"] is not None and el["typed"] < 16:
                        findings.append("%s: %s is typed into at %gpx; 16 or more keeps iOS from zooming"
                                        % (head, el["sel"], el["typed"]))
                    if el["unnamed"]:
                        findings.append("%s: %s has no name or label" % (head, el["sel"]))
                for spot in data["texts"]:
                    front, back = parse_color(spot["color"]), parse_color(spot["ground"])
                    if front is None or back is None:
                        unchecked.append("%s: “%s” in %s: %s on %s is not a color this reads"
                                         % (head, spot["what"], spot["sel"], spot["color"], spot["ground"]))
                        continue
                    ratio = contrast(over(front, back), back[:3])
                    need = text_threshold(spot["size"], spot["bold"])
                    if ratio < need:
                        findings.append("%s: “%s” in %s is %.2f:1 on %s, needs %.1f"
                                        % (head, spot["what"], spot["sel"], ratio, spot["ground"], need))
                if data["unjudged"]:
                    unchecked.append("%s: %d text(s) over a picture, a gradient or a see-through ground"
                                     % (head, data["unjudged"]))
                for sel in data["imgs"]:
                    findings.append("%s: %s has no alt" % (head, sel))
        finally:
            browser.close()
    return findings, unchecked


def run_contrast(fg: str, ground: str) -> int:
    print(ratio_report(fg, ground))
    return 0


def run_css(paths) -> int:
    missing = [str(path) for path in paths if not Path(path).is_file()]
    if missing:
        raise DesignBriefError("no such stylesheet: %s" % ", ".join(missing))
    failed = False
    for path in paths:
        findings, unchecked = stylesheet_report(Path(path))
        failed = failed or bool(findings)
        print(lines(findings, unchecked, str(path)))
    return 1 if failed else 0


def run_godot(base=".", grounds=(), font_sizes="", pixel: bool = False, max_overrides=None) -> int:
    base = Path(base)
    if not base.is_dir():
        raise DesignBriefError("no such folder: %s" % base)
    if not godot_files(base):
        raise DesignBriefError("no .tscn, .tres or project.godot under %s" % base)
    findings, unchecked = godot_report(base, grounds or (), parse_sizes(font_sizes) if font_sizes else None,
                                       pixel, max_overrides)
    print(lines(findings, unchecked, str(base)))
    return 1 if findings else 0


def run_page(target: str, widths: str = "", channel: str = "chrome") -> int:
    findings, unchecked = page_report(target_url(target), parse_widths(widths), channel)
    print(lines(findings, unchecked, target))
    sys.stdout.flush()
    return 1 if findings else 0
