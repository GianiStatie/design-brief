"""`scan`: what arithmetic can judge, with no model and no browser needed for the core.

The core reads colors and sizes and answers the thresholds a screen is held
to. Standard library only, so it runs anywhere, on anything, for good. The
page pass drives a browser over an optional `browser` extra; a system browser
serves, so nothing has to be downloaded to install it.

Exit codes: 0 passes, 1 findings, 2 could not run.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

TEXT_RATIO = 4.5      # WCAG 1.4.3, body text
LARGE_RATIO = 3.0     # 24px, or 18.66px bold
AAA_RATIO = 7.0
TARGET_SIZE = 44.0    # the web pack's tap target (W-04), CSS px
DEFAULT_WIDTHS = (375, 390, 1280)

# The limits of reading CSS as text: no cascade, no inheritance, no computed
# values. A pair is judged from one declaration block's own words.
COLOR = re.compile(r"#(?:[0-9a-f]{3,8})|rgba?\([^)]*\)", re.I)
HEX_VALUE = re.compile(r"^#([0-9a-f]{3,8})$", re.I)
FUNCTION = re.compile(r"^rgba?\(\s*([^)]+)\s*\)$", re.I)
VAR = re.compile(r"var\(\s*(--[\w-]+)\s*(?:,\s*([^()]+?))?\s*\)")
COMMENT = re.compile(r"/\*.*?\*/", re.S)
BLOCK = re.compile(r"([^{}]+)\{([^{}]*)\}")
DECL = re.compile(r"(-?-?[\w-]+)\s*:\s*([^;{}]+)")
NAMED = {"transparent": (0, 0, 0, 0.0), "white": (255, 255, 255, 1.0), "black": (0, 0, 0, 1.0)}
ROOT_PX = 16.0


def parse_color(text: str):
    """A color from hex (#rgb, #rgba, #rrggbb, #rrggbbaa), rgb(), rgba() or a name."""
    word = text.strip().strip("'\"").lower()
    if word in NAMED:
        return NAMED[word]
    match = HEX_VALUE.match(word)
    if match:
        digits = match.group(1)
        digits = "".join(ch * 2 for ch in digits) if len(digits) <= 4 else digits
        if len(digits) in (6, 8):
            values = [int(digits[i:i + 2], 16) / 255 for i in range(0, len(digits), 2)]
            return tuple(values[:3]) + ((values[3],) if len(values) == 4 else (1.0,))
        return None
    match = FUNCTION.match(word)
    if match:
        # rgb(0 0 0 / 0.5) puts the alpha behind a slash; rgba(0, 0, 0, 0.5) carries it as the fourth number.
        inner = match.group(1).strip()
        alpha = 1.0
        if "/" in inner:
            inner, tail = inner.split("/", 1)
            tail = tail.strip()
            alpha = float(tail[:-1]) / 100 if tail.endswith("%") else float(tail)
        parts = [(float(token.rstrip("%")), token.endswith("%"))
                 for token in re.split(r"[ ,]+", inner.strip()) if re.fullmatch(r"[+-]?[\d.]+%?", token)]
        if len(parts) < 3:
            return None
        scale = 100.0 if parts[0][1] else 255.0
        rgb = tuple(max(0.0, min(1.0, value / scale)) for value, _ in parts[:3])
        if len(parts) > 3:
            value, is_percent = parts[3]
            alpha = value / 100.0 if is_percent else value
        return rgb + (max(0.0, min(1.0, alpha)),)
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
    """The ratio a declaration block's own font-size and weight asks for."""
    size = 16.0
    bold = False
    match = re.search(r"font-size\s*:\s*([\d.]+)(px|rem)?", block)
    if match:
        size = float(match.group(1)) * (root_px if match.group(2) == "rem" else 1.0)
    weight = re.search(r"font-weight\s*:\s*(\d+|bold[^;]*)", block)
    bold = bool(weight and (weight.group(1).startswith("bold") or (weight.group(1).isdigit() and int(weight.group(1)) >= 700)))
    return text_threshold(size, bold)


def css_pairs(path: Path) -> list[dict]:
    """Every color/background pair the file states, with its selector.

    Returns finding-shaped dicts; a color that resolves to nothing is named,
    not guessed at.
    """
    text = COMMENT.sub("", path.read_text(encoding="utf-8", errors="replace"))
    known: dict[str, str] = {}

    def resolve(value: str) -> str:
        def fill(match):
            resolved = known.get(match.group(1).lower(), (match.group(2) or "").strip())
            return resolve(resolved) if VAR.search(resolved) else resolved
        return VAR.sub(fill, value)

    pairs: list[dict] = []
    for selector, body in BLOCK.findall(text):
        decls = dict(reversed([(prop.strip().lower(), value.strip())
                               for prop, value in DECL.findall(body)]))
        for prop, value in decls.items():
            if prop.startswith("--"):
                known[prop] = value
        colors = [c for prop in ("color",) if prop in decls for c in COLOR.findall(resolve(decls[prop]))]
        grounds = [c for prop in ("background", "background-color") if prop in decls
                   for c in COLOR.findall(resolve(decls[prop]))]
        if not colors or not grounds:
            continue
        need = text_threshold_of(body)
        for fg in colors:
            front = parse_color(fg)
            for ground in grounds:
                back = parse_color(ground)
                if front is None or back is None:
                    pairs.append({"selector": selector.strip(), "fg": fg, "ground": ground,
                                  "ratio": None, "need": need, "note": "not readable as a CSS value"})
                    continue
                ratio = contrast(over(front, back), back[:3])
                pairs.append({"selector": selector.strip(), "fg": fg, "ground": ground,
                              "ratio": round(ratio, 3), "need": need, "note": ""})
    return pairs


def css_findings(path: Path) -> list[str]:
    findings = []
    for pair in css_pairs(path):
        if pair["ratio"] is None:
            findings.append("%s: %s on %s — %s" % (pair["selector"], pair["fg"], pair["ground"], pair["note"]))
        elif pair["ratio"] < pair["need"]:
            findings.append("%s: %s on %s is %.2f:1, needs %.1f"
                            % (pair["selector"], pair["fg"], pair["ground"], pair["ratio"], pair["need"]))
    return findings


def ratio_report(fg: str, ground: str) -> str:
    """One paired-color verdict, as the CLI prints it."""
    front, back = parse_color(fg), parse_color(ground)
    if front is None or back is None:
        return "could not read %s or %s as a color" % (fg, ground)
    if front[3] < 1.0:
        ratio = min(contrast(over(front, (1, 1, 1)), back[:3]), contrast(over(front, (0, 0, 0)), back[:3]))
    else:
        ratio = contrast(front[:3], back[:3])
    marks = ", ".join("%s %s" % (label, "ok" if ratio >= need else "FAIL")
                      for need, label in ((TEXT_RATIO, "text 4.5"), (LARGE_RATIO, "large 3.0"), (AAA_RATIO, "AAA 7")))
    return "%.2f:1 (%s)" % (ratio, marks)


# --- the page pass -----------------------------------------------------------

PAGE_JS = """
() => {
  const visible = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const short = (el) => (el.getAttribute('aria-label') || el.textContent || '').trim().slice(0, 30);
  const name = (el) => el.tagName.toLowerCase() +
    (el.className && el.className.toString().trim() ? '.' + el.className.toString().trim().split(/\\s+/)[0] : '');
  const interactive = [...document.querySelectorAll(
    'button, a, input, select, textarea, [role="button"], [role="tab"], summary')]
    .filter(el => visible(el))
    .map(el => { const r = el.getBoundingClientRect(); return {
      sel: name(el), what: short(el), w: Math.round(r.width), h: Math.round(r.height),
      font: parseFloat(getComputedStyle(el).fontSize),
      unnamed: !(el.getAttribute('aria-label') || el.getAttribute('alt') || el.textContent.trim().length ||
                 (el.getElementsByTagName('img')[0] && el.getElementsByTagName('img')[0].getAttribute('alt'))) }; });
  const texts = [...document.querySelectorAll('h1,h2,h3,h4,h5,p,span,li,label,small,strong,em,button,a,dd,dt')]
    .filter(el => visible(el) && el.children.length === 0 && el.textContent.trim().length > 0)
    .map(el => { const s = getComputedStyle(el); let ground = 'rgba(255, 255, 255, 1)';
      for (let node = el; node; node = node.parentElement) {
        const c = getComputedStyle(node).backgroundColor;
        if (c && !c.startsWith('rgba(0, 0, 0, 0')) { ground = c; break; } }
      return { sel: name(el), what: el.textContent.trim().slice(0, 30), color: s.color, ground,
               size: parseFloat(s.fontSize), bold: parseInt(s.fontWeight) >= 700 }; });
  const imgs = [...document.querySelectorAll('img')].filter(el => visible(el) && !el.getAttribute('alt'))
    .map(el => name(el));
  return { scroll: document.documentElement.scrollWidth, inner: window.innerWidth,
           interactive, texts, imgs };
}
"""


def page_findings(target: str, widths, channel: str) -> tuple[list, bool]:
    """What a browser sees that text cannot: overflow, targets, contrast, names.

    Returns the findings and whether the run happened; a page that did not
    open is a finding, a browser that could not start is not.
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return (["the page pass needs playwright: pip install \"design-brief[browser]\", "
                 "or use the core: scan css, scan contrast"], False)
    url = target if "://" in target else Path(target).resolve().as_uri()
    findings = []
    with sync_playwright() as playwright:
        browser = None
        for attempt in (channel, None):
            try:
                browser = playwright.chromium.launch(channel=attempt)
                break
            except Exception:
                continue
        if browser is None:
            return (["no browser: install Chrome, or pip install \"design-brief[browser]\" \"playwright\" and run it once"], False)
        for width in widths:
            head = "%dpx" % width
            page = browser.new_page(viewport={"width": width, "height": 900})
            try:
                page.goto(url, wait_until="networkidle")
                data = page.evaluate(PAGE_JS)
            except Exception as error:
                findings.append("%s: the page did not open: %s" % (head, error))
                page.close()
                continue
            if data["scroll"] > data["inner"]:
                findings.append("%s: the page scrolls sideways: %dpx of content in %d" % (head, data["scroll"], data["inner"]))
            for el in data["interactive"]:
                if el["w"] < TARGET_SIZE or el["h"] < TARGET_SIZE:
                    findings.append("%s: %s “%s” is %dx%d, needs %d each way"
                                    % (head, el["sel"], el["what"], el["w"], el["h"], int(TARGET_SIZE)))
                if el["sel"].startswith(("input.", "input", "textarea")) and el["font"] < 16:
                    findings.append("%s: a typed-in box's text is %gpx; 16 or more keeps iOS from zooming" % (head, el["font"]))
                if el["unnamed"]:
                    findings.append("%s: %s has no name or label" % (head, el["sel"]))
            for spot in data["texts"]:
                front, back = parse_color(spot["color"]), parse_color(spot["ground"])
                if front is None or back is None:
                    continue
                front = over(front, back) if front[3] < 1 else front[:3]
                ratio = contrast(front, back[:3])
                if ratio < text_threshold(spot["size"], spot["bold"]):
                    findings.append("%s: “%s” in %s is %.2f:1 on %s, needs %.1f"
                                    % (head, spot["what"], spot["sel"], ratio, spot["ground"], text_threshold(spot["size"], spot["bold"])))
            for sel in data["imgs"]:
                findings.append("%s: %s has no alt" % (head, sel))
            page.close()
        browser.close()
    return (findings, True)


def run(argv) -> int:
    if not argv:
        return 2
    kind, rest = argv[0], argv[1:]
    if kind == "contrast":
        if len(rest) != 2:
            print("contrast takes two colors: design-brief scan contrast <fg> <ground>", file=sys.stderr)
            return 2
        print(ratio_report(*rest))
        return 0
    if kind == "css":
        path = Path(rest[0]) if rest else None
        if path is None or not path.is_file():
            print("css takes one stylesheet path", file=sys.stderr)
            return 2
        findings = css_findings(path)
        print("".join("- %s\n" % f for f in findings) + "%d finding(s) in %s" % (len(findings), path))
        return 1 if findings else 0
    if kind == "page":
        if not rest:
            print("page takes a URL or an HTML file; flags: --widths 375,390,1280 --channel chrome|chromium", file=sys.stderr)
            return 2
        widths = DEFAULT_WIDTHS
        channel = "chrome"
        flags = [a for a in rest[1:] if a.startswith("--")]
        for flag in flags:
            key, _, value = flag.partition("=")
            if key == "--widths":
                widths = [int(w) for w in value.split(",") if w.strip()]
            if key == "--channel":
                channel = value or channel
        findings, ran = page_findings(rest[0], widths or DEFAULT_WIDTHS, channel)
        print("".join("- %s\n" % f for f in findings) + "%d finding(s) on %s" % (len(findings), rest[0]))
        return 0 if not ran and not findings else (2 if not ran else (1 if findings else 0))
    print("scan knows: contrast, css, page", file=sys.stderr)
    return 2
