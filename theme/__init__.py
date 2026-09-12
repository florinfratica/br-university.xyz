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

Everything returns a plain HTML string, so pieces compose with +. The stylesheet lives beside this file as
style.css and is inlined into the page at build time, which keeps a published page to a single request.
"""
import html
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


TIDY_URL = """
// /index.html and / serve the same page; keep the tidy one in the address bar.
(function(){try{var p=location.pathname;if(p.slice(-11)==='/index.html'){history.replaceState(null,'',p.slice(0,-10)+location.search+location.hash);}}catch(e){}})();
"""

TIP_JS = """
(function(){
  var tip=document.getElementById('tip'),cur=null;
  function show(q){
    cur=q; tip.textContent=q.getAttribute('data-tip'); tip.classList.add('on');
    var r=q.getBoundingClientRect(),b=tip.getBoundingClientRect();
    var x=Math.max(8,Math.min(r.left+r.width/2-b.width/2,window.innerWidth-b.width-8));
    var y=r.top-b.height-8; if(y<8){y=r.bottom+8;}
    tip.style.left=x+'px'; tip.style.top=y+'px';
  }
  function hide(){cur=null; tip.classList.remove('on');}
  document.addEventListener('mouseover',function(e){var q=e.target.closest&&e.target.closest('.q'); if(q&&q!==cur){show(q);} });
  document.addEventListener('mouseout',function(e){var q=e.target.closest&&e.target.closest('.q'); if(q){hide();} });
  document.addEventListener('focusin',function(e){var q=e.target.closest&&e.target.closest('.q'); if(q){show(q);} });
  document.addEventListener('focusout',hide);
  document.addEventListener('keydown',function(e){if(e.key==='Escape'){hide();}});
  window.addEventListener('scroll',hide,true);
  window.addEventListener('resize',hide);
})();
"""


def esc(s):
    return html.escape(str(s), quote=False)


def css():
    return open(os.path.join(HERE, "style.css")).read()


# ---------------------------------------------------------------- page furniture
def page(body, title=TITLE, nav=(), brand=BRAND, intro=INTRO, footer=FOOTER, description=None, home="/", path="/"):
    """A complete document: masthead, nav, the body you pass, footer."""
    navhtml = "".join(f'<a class="on" href="{esc(href)}">{esc(label)}</a>' if on else f'<a href="{esc(href)}">{esc(label)}</a>'
                      for label, href, on in nav)
    meta = f'<meta name="description" content="{html.escape(description, quote=True)}">' if description else ""
    meta += f'<link rel="canonical" href="{SITE_URL}{path}">"'.rstrip('"')
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>{meta}{ICONS}<style>{css()}</style></head><body>
<header><div class="in">
<div class="brand"><a href="{esc(home)}">{esc(brand[0])} <em>{esc(brand[1])}</em></a></div>
<p>{intro}</p>
</div></header>
<nav><div class="in">{navhtml}</div></nav>
<main>
{body}
</main>{f"""
<footer>{footer}</footer>""" if footer else ""}
<div id="tip" role="tooltip"></div><script>{TIDY_URL}{TIP_JS}</script>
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


# ---------------------------------------------------------------- output
def write(name, html_text):
    """Write a page into the site root and report where it went."""
    out = os.path.join(SITE, name)
    open(out, "w").write(html_text)
    return out
