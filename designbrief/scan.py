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
        findings, unchecked = css_report(Path(path))
        failed = failed or bool(findings)
        print(lines(findings, unchecked, str(path)))
    return 1 if failed else 0


def run_page(target: str, widths: str = "", channel: str = "chrome") -> int:
    findings, unchecked = page_report(target_url(target), parse_widths(widths), channel)
    print(lines(findings, unchecked, target))
    sys.stdout.flush()
    return 1 if findings else 0
