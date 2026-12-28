"""Blackout Rugby University — the shared look and the reusable pieces every study page is built from.

A study's own build script does the analysis and calls these to render:

    import theme as T
    T.write("index.html", T.page(
        title="Discipline — Blackout Rugby University",
        nav=[("Discipline", "index.html", True)],
        body=T.hero(kicker=..., title=..., lede=...)
             + T.card("The data", T.tiles([...]) + T.body("<p>...</p>"))
             + T.card("Everything by position", T.table(head=[...], body=trs) + T.note("...")),
    ))

Everything returns a plain HTML string, so pieces compose with +. The stylesheet and the script are shared
files, /assets/site.css and /assets/site.js, so the look and the menu change without a rebuild.
"""
import html
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)

BRAND = ("Blackout Rugby", "University")
TITLE = "Blackout Rugby University"  # the browser tab title, the same on every page
SITE_URL = "https://br-university.xyz"
ICONS = ('<link rel="icon" href="/favicon.svg" type="image/svg+xml">'
         '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">'
         '<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16x16.png">'
         '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">'
         '<link rel="mask-icon" href="/safari-pinned-tab.svg" color="#4D5816">'
         '<link rel="shortcut icon" href="/favicon.ico">'
         '<meta name="theme-color" content="#4D5816">')
INTRO = ('Answers for Blackout Rugby managers, built from data instead of forum lore. Each study on '
         '<a href="https://www.blackoutrugby.com/" target="_blank" rel="noopener">Blackout Rugby Classic</a> '
         'takes a single question about how the game actually works, settles it with real data, and publishes the '
         'tables behind the answer.')
# No footer for now; pass footer="..." to page() to bring one back.
FOOTER = ""


# The menu, the tooltips and the styles live in /assets/site.js and /assets/site.css, which every page links: changing the
# menu or the look is an edit to those files, with no rebuild.


def site_nav(current=None):
    """Kept for the build scripts that still pass nav=site_nav(...). The menu is drawn by /assets/site.js, which reads
    the current page from the address."""
    return ()


def esc(s):
    return html.escape(str(s), quote=False)


# ---------------------------------------------------------------- page furniture
def page(body, title=TITLE, nav=(), brand=BRAND, intro=INTRO, footer=FOOTER, description=None, home="/", path="/"):
    """A complete document: masthead, nav, the body you pass, footer."""
    meta = f'<meta name="description" content="{html.escape(description, quote=True)}">' if description else ""
    meta += f'<link rel="canonical" href="{SITE_URL}{path}">"'.rstrip('"')
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>{meta}{ICONS}<link rel="stylesheet" href="/assets/site.css"></head><body>
<header><div class="in">
<div class="brand"><a href="{esc(home)}">{esc(brand[0])} <em>{esc(brand[1])}</em></a></div>
<p>{intro}</p>
</div></header>
<nav aria-label="Site"><div class="in"></div></nav>
<main>
{body}
</main>{f"""
<footer>{footer}</footer>""" if footer else ""}
<div id="tip" role="tooltip"></div><script src="/assets/site.js"></script>
</body></html>"""


def hero(title, lede, kicker=""):
    """The study's own title block: the study title, the one-paragraph summary, and optionally a small green kicker above."""
    k = f'<div class="kicker">{kicker}</div>\n' if kicker else ""
    return (f'<section class="studyhead"><div class="body">\n'
            f'{k}<h1>{esc(title)}</h1>\n'
            f'<p class="lede">{lede}</p>\n</div></section>\n')


def card(title, body, hint=""):
    """A titled white panel. `body` is already-rendered HTML — tiles, a table, prose, or several in a row."""
    h = f'<span class="hint">{hint}</span>' if hint else ""
    return f'<section>\n<div class="head"><h2>{esc(title)}</h2>{h}</div>\n{body}\n</section>\n'


def body(inner):
    """Padded prose area inside a card."""
    return f'<div class="body">{inner}</div>'


def bullets(items, intro=""):
    """A list, optionally led by a paragraph. Both sit in one padded block so the gap between them is
    the paragraph's own margin rather than two lots of card padding."""
    return body(intro + "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>")


def tiles(items):
    """items: (value, label) pairs, laid out as a responsive row of stat tiles."""
    return ('<div class="tiles">'
            + "".join(f'<div class="tile"><div class="v">{v}</div><div class="l">{esc(l)}</div></div>' for v, l in items)
            + "</div>")


def tip(text, formula=None, mark="?"):
    """A small ? next to a label. Hovering or focusing it shows `text` in a bubble, and when `formula`
    is given it is set off on its own line underneath, labelled FORMULA.
    Safe anywhere, including inside a scrolling table header, because the bubble is positioned at the
    document level rather than inside the element."""
    body = f"{text}\n\nFORMULA: {formula}" if formula else str(text)
    t = html.escape(body, quote=True)
    return f'<button class="q" type="button" data-tip="{t}" aria-label="{t}">{mark}</button>'


def note(text):
    return f'<p class="note">{text}</p>'


def legend(items):
    """items: (colour, text) pairs; a colour renders a swatch before the text, None renders plain text."""
    out = ""
    for colour, text in items:
        sw = f'<i class="sw" style="background:{colour}"></i>' if colour else ""
        out += f"<span>{sw}{text}</span>"
    return f'<div class="legend">{out}</div>'


def heat_legend(good="rgba(124,179,20,.42)", mid="rgba(245,190,60,.42)", bad="rgba(205,55,25,.42)", tail=""):
    """The standard three-swatch scale used under a colour-washed table."""
    sw = lambda c, t: f'<span><i class="sw" style="background:{c}"></i>{t}</span>'
    return ('<div class="legend">' + sw(good, "good for the team") + sw(mid, "middling") + sw(bad, "costly")
            + (f"<span>{tail}</span>" if tail else "") + "</div>")


# ---------------------------------------------------------------- tables
def table(head, body, tall=False):
    """head: one or two rows of cells, each cell either a label or (label, {colspan, rowspan, stick}).
       Two rows render as an uppercase band row above the column row, with the sticky corner spanning both.
       body: the <tr> markup for the table body."""
    rows = [head] if head and not isinstance(head[0], list) else list(head)
    out = ""
    for i, row in enumerate(rows):
        cls = ("bands" if i == 0 else "banded") if len(rows) > 1 else ""
        cells = ""
        for cell in row:
            label, opt = cell if isinstance(cell, tuple) else (cell, {})
            a = ""
            if opt.get("colspan"):
                a += f' colspan="{opt["colspan"]}"'
            if opt.get("rowspan"):
                a += f' rowspan="{opt["rowspan"]}"'
            klass = " ".join(filter(None, ["l" if opt.get("left") or opt.get("stick") else "", "stick" if opt.get("stick") else ""]))
            if klass:
                a += f' class="{klass}"'
            cells += f"<th{a}>{label}</th>"
        out += f'<tr class="{cls}">{cells}</tr>' if cls else f"<tr>{cells}</tr>"
    return (f'<div class="wrap{" tall" if tall else ""}"><table><thead>{out}</thead>'
            f"<tbody>{body}</tbody></table></div>")


def grouphead(label, span):
    """A full-width divider row inside a table body."""
    return f'<tr class="grouphead"><td class="l" colspan="{span}">{label}</td></tr>'


# ---------------------------------------------------------------- numbers in cells
def heat(v, lo, hi, good_high=False):
    """Continuous green -> amber -> red wash, light enough to keep the number readable."""
    if v is None:
        return ""
    t = 0.0 if hi == lo else max(0.0, min(1.0, (v - lo) / (hi - lo)))
    if good_high:
        t = 1 - t
    stops = ((124, 179, 20), (245, 190, 60), (205, 55, 25))
    if t <= 0.5:
        a, b, f = stops[0], stops[1], t * 2
    else:
        a, b, f = stops[1], stops[2], (t - 0.5) * 2
    rgb = tuple(round(a[i] + (b[i] - a[i]) * f) for i in range(3))
    return f"background:rgba({rgb[0]},{rgb[1]},{rgb[2]},{0.14 + 0.34 * abs(t - 0.5) * 2:.2f})"


def num(v, n=None, lo=None, hi=None, good_high=False, fmt="{:.2f}", mincell=20):
    """A numeric cell, colour-washed against lo/hi. Cells resting on fewer than `mincell` observations are greyed."""
    if v is None or (n is not None and n < mincell):
        return f'<td class="thin">{"–" if v is None else fmt.format(v)}</td>'
    st = heat(v, lo, hi, good_high) if lo is not None else ""
    return f'<td style="{st}">{fmt.format(v)}</td>'


def bar(v, vmax, fmt="{:.2f}×"):
    """A numeric cell with a proportional bar behind it."""
    if v is None:
        return '<td class="thin">–</td>'
    w = 0 if not vmax else max(0, min(100, v / vmax * 100))
    return f'<td class="bar"><i style="width:{w:.0f}%"></i>{fmt.format(v)}</td>'


def count(v, fmt="{:,}"):
    return f'<td class="n">{fmt.format(v)}</td>'


def label(text, sticky=True):
    return f'<td class="l">{text}</td>' if sticky else f'<td style="text-align:left">{text}</td>'


def row(cells, cls=""):
    return f'<tr class="{cls}">{"".join(cells)}</tr>' if cls else f'<tr>{"".join(cells)}</tr>'


# ---------------------------------------------------------------- charts
def nice_ticks(lo, hi, want=5):
    """A short list of round tick values covering lo..hi."""
    span = (hi - lo) or 1
    raw = span / want
    mag = 10 ** math.floor(math.log10(raw))
    step = min((m * mag for m in (1, 2, 2.5, 5, 10)), key=lambda s: abs(s - raw))
    t0 = math.floor(lo / step) * step
    out, v = [], t0
    while v <= hi + step * 0.001:
        if v >= lo - step * 0.001:
            out.append(round(v, 10))
        v += step
    return out


def scatter(points, xlabel, ylabel, title="", sub="", xmax=None, ymax=None, xfmt="{:g}", yfmt="{:g}",
            median=None, width=460, height=330):
    """One scatter panel as inline SVG, sized by its viewBox so it scales with the column.

    points: dicts with x, y, and optionally cls ("lo" or "hi" to mark an extreme), tag (a short label
    drawn beside the point) and tip (hover text). Everything else is drawn recessive: a light grid,
    thin axes, and the marks themselves.
    """
    L, R, T, B = 52, 14, 12, 36
    xs = [p["x"] for p in points] or [0]
    ys = [p["y"] for p in points] or [0]
    x1 = xmax if xmax is not None else max(xs) * 1.06
    y1 = ymax if ymax is not None else max(ys) * 1.06
    x1 = x1 or 1
    y1 = y1 or 1
    px = lambda v: L + (v / x1) * (width - L - R)
    py = lambda v: height - B - (v / y1) * (height - T - B)
    xt, yt = nice_ticks(0, x1), nice_ticks(0, y1)
    fx = xfmt if callable(xfmt) else xfmt.format
    fy = yfmt if callable(yfmt) else yfmt.format
    g = "".join(f'<line class="grid" x1="{L}" x2="{width - R}" y1="{py(t):.1f}" y2="{py(t):.1f}"/>' for t in yt)
    g += "".join(f'<line class="grid" x1="{px(t):.1f}" x2="{px(t):.1f}" y1="{T}" y2="{height - B}"/>' for t in xt)
    ax = (f'<line class="axis" x1="{L}" x2="{width - R}" y1="{height - B}" y2="{height - B}"/>'
          f'<line class="axis" x1="{L}" x2="{L}" y1="{T}" y2="{height - B}"/>')
    lab = "".join(f'<text class="tick" x="{px(t):.1f}" y="{height - B + 14}" text-anchor="middle">{esc(fx(t))}</text>' for t in xt)
    lab += "".join(f'<text class="tick" x="{L - 7}" y="{py(t) + 3.5:.1f}" text-anchor="end">{esc(fy(t))}</text>' for t in yt)
    lab += (f'<text class="axlab" x="{(L + width - R) / 2:.0f}" y="{height - 4}" text-anchor="middle">{esc(xlabel)}</text>'
            f'<text class="axlab" transform="rotate(-90 12 {(T + height - B) / 2:.0f})" x="12" y="{(T + height - B) / 2:.0f}" text-anchor="middle">{esc(ylabel)}</text>')
    med = ""
    if median is not None:
        med = (f'<line class="med" x1="{px(median):.1f}" x2="{px(median):.1f}" y1="{T}" y2="{height - B}"/>'
               f'<text class="medlab" x="{px(median) + 4:.1f}" y="{T + 10}">median {esc(fx(round(median, 2)))}</text>')
    dots, marked = "", []
    for p in sorted(points, key=lambda p: bool(p.get("cls"))):
        cx, cy = px(min(p["x"], x1)), py(min(p["y"], y1))
        cls = "dot " + p.get("cls", "")
        tip = f' class="q {cls}" data-tip="{html.escape(str(p["tip"]), quote=True)}" tabindex="0"' if p.get("tip") else f' class="{cls}"'
        dots += f'<circle{tip} cx="{cx:.1f}" cy="{cy:.1f}" r="{5 if p.get("cls") else 3.4}"/>'
        if p.get("tag"):
            marked.append(dict(cx=cx, cy=cy, left=p["x"] > x1 * 0.5, text=p["tag"], cls=p.get("cls", "")))
    # each extreme group gets one label column just outside its own cluster, with the labels pushed apart
    # vertically so two players at the same rate do not print on top of each other and a leader line back to
    # the point it belongs to
    tags = ""
    groups = {}
    for m in marked:
        groups.setdefault(m["cls"] or "_", []).append(m)
    for i, (cls, group) in enumerate(sorted(groups.items(), key=lambda kv: sum(m["cx"] for m in kv[1]) / len(kv[1]))):
        group.sort(key=lambda m: m["cy"])
        gap, prev = 13.0, None
        for m in group:
            m["ly"] = m["cy"] if prev is None else max(m["cy"], prev + gap)
            prev = m["ly"]
        overflow = group[-1]["ly"] - (height - B)
        if overflow > 0:
            for m in group:
                m["ly"] -= overflow
        outward_left = i == 0 and len(groups) > 1
        left = min(m["cx"] for m in group) - 11
        right = max(m["cx"] for m in group) + 11
        lx = (left if left >= L + 8 else right) if outward_left else (right if right <= width - R - 8 else left)
        lx = max(L + 8, min(lx, width - R - 8))
        end_anchor = lx < sum(m["cx"] for m in group) / len(group)
        for m in group:
            if abs(m["ly"] - m["cy"]) > 3 or abs(lx - m["cx"]) > 14:
                tags += (f'<line class="lead" x1="{m["cx"] + (-6 if end_anchor else 6):.1f}" y1="{m["cy"]:.1f}" '
                         f'x2="{lx + (3 if end_anchor else -3):.1f}" y2="{m["ly"]:.1f}"/>')
            tags += (f'<text class="tag {m["cls"]}" x="{lx:.1f}" y="{m["ly"] + 4:.1f}" '
                     f'text-anchor="{"end" if end_anchor else "start"}">{esc(m["text"])}</text>')
    head = f'<div class="charthead"><b>{esc(title)}</b>{f"<span>{esc(sub)}</span>" if sub else ""}</div>' if title else ""
    return (f'<figure class="chart">{head}<svg viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(f"{title}: {ylabel} against {xlabel}", quote=True)}">'
            f'{g}{med}{ax}{lab}{dots}{tags}</svg></figure>')


def charts(panels):
    """A responsive row of scatter panels."""
    return '<div class="charts">' + "".join(panels) + "</div>"


# ---------------------------------------------------------------- output
def write(name, html_text):
    """Write a page into the site (name may include a folder, e.g. studies/experience.html) and report where it went."""
    out = os.path.join(SITE, name)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(html_text)
    return out
