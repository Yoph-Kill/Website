#!/usr/bin/env python3
"""Yoph static site builder.

Reads content/site.json and content/pages/*.json and writes the whole site.
Run `python3 build.py` to rebuild, `python3 build.py --check` to validate links.

Authoring guide: docs/AUTHORING.md
"""
from __future__ import annotations

import html
import json
import posixpath
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
PAGE_SOURCE = CONTENT / "pages"

SITE = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
WINGS = {w["id"]: w for w in SITE["wings"]}

PAGES: list[dict] = []
BY_SLUG: dict[str, dict] = {}


# ---------------------------------------------------------------- utilities

def esc(text) -> str:
    return html.escape(str(text), quote=False)


def attr(text) -> str:
    return html.escape(str(text), quote=True)


def slug_of(page: dict) -> str:
    return page["slug"]


def page_path(page: dict) -> str:
    return page.get("path") or f"pages/{page['slug']}.html"


def depth_of(page: dict) -> int:
    return len(Path(page_path(page)).parent.parts)


def root_of(page: dict) -> str:
    return "../" * depth_of(page)


def href_to(page: dict, target: dict) -> str:
    """Relative href from `page` to a link target ({page: slug} or {href: raw})."""
    if "page" in target:
        dest = BY_SLUG.get(target["page"])
        if dest is None:
            raise SystemExit(f"{page['slug']}: unknown link target {target['page']!r}")
        start = Path(page_path(page)).parent
        return posixpath.relpath(page_path(dest), start)
    return target["href"]


def render_link(page: dict, target: dict, label: str | None = None, cls: str = "") -> str:
    href = href_to(page, target)
    text = esc(label if label is not None else target.get("label", href))
    external = ' target="_blank" rel="noreferrer"' if href.startswith("http") else ""
    cls_attr = f' class="{attr(cls)}"' if cls else ""
    return f'<a href="{attr(href)}"{cls_attr}{external}>{text}</a>'


def inline(text: str) -> str:
    """Escape text but keep a minimal inline syntax: **bold**, `code`, *em*."""
    out = esc(text)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", out)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    return out


def paragraphs(body) -> str:
    if isinstance(body, str):
        body = [body]
    return "".join(f"<p>{inline(p)}</p>" for p in body)


def eyebrow(text) -> str:
    return f'<p class="eyebrow">{esc(text)}</p>' if text else ""


# ------------------------------------------------------------------ blocks

BLOCKS = {}


def block(kind):
    def register(fn):
        BLOCKS[kind] = fn
        return fn
    return register


@block("prose")
def _prose(b, page, root):
    body = b.get("body", [])
    head = ""
    if b.get("eyebrow"):
        head += eyebrow(b["eyebrow"])
    if b.get("heading"):
        head += f'<h2>{esc(b["heading"])}</h2>'
    extra = ' class="prose prose-wide reveal"' if b.get("wide") else ' class="prose reveal"'
    return f"<section{extra}>{head}{paragraphs(body)}</section>"


@block("cards")
def _cards(b, page, root):
    items = []
    for item in b.get("items", []):
        link = ""
        if item.get("link"):
            link = f'<p class="card-link">{render_link(page, item["link"], item["link"].get("label", "open"), "arrow")}</p>'
        items.append(
            '<article class="card tilt reveal">'
            f'{eyebrow(item.get("eyebrow"))}'
            f'<h3>{esc(item.get("title", ""))}</h3>'
            f'<p>{inline(item.get("text", ""))}</p>'
            f'{link}</article>'
        )
    head = eyebrow(b.get("eyebrow")) + (f'<h2>{esc(b["heading"])}</h2>' if b.get("heading") else "")
    return f'<section class="section reveal">{head}<div class="cards">{"".join(items)}</div></section>'


@block("stats")
def _stats(b, page, root):
    items = "".join(
        f'<div class="stat"><span class="stat-value">{esc(i.get("value", ""))}</span>'
        f'<span class="stat-label">{esc(i.get("label", ""))}</span></div>'
        for i in b.get("items", [])
    )
    return f'<section class="section reveal"><div class="stats">{items}</div></section>'


@block("steps")
def _steps(b, page, root):
    items = "".join(
        f'<li class="step reveal"><span class="step-num">{n:02d}</span>'
        f'<div><h3>{esc(i.get("title", ""))}</h3><p>{inline(i.get("text", ""))}</p></div></li>'
        for n, i in enumerate(b.get("items", []), start=1)
    )
    head = eyebrow(b.get("eyebrow")) + (f'<h2>{esc(b["heading"])}</h2>' if b.get("heading") else "")
    return f'<section class="section reveal">{head}<ol class="steps">{items}</ol></section>'


@block("list")
def _list(b, page, root):
    items = "".join(
        f'<li><strong>{esc(i.get("title", ""))}</strong> <span>{inline(i.get("text", ""))}</span></li>'
        for i in b.get("items", [])
    )
    head = eyebrow(b.get("eyebrow")) + (f'<h2>{esc(b["heading"])}</h2>' if b.get("heading") else "")
    return f'<section class="section reveal">{head}<ul class="list">{items}</ul></section>'


@block("quote")
def _quote(b, page, root):
    cite = f'<cite>{esc(b["cite"])}</cite>' if b.get("cite") else ""
    return f'<blockquote class="quote reveal"><p>{inline(b.get("text", ""))}</p>{cite}</blockquote>'


@block("callout")
def _callout(b, page, root):
    return (
        '<aside class="callout reveal">'
        f'{eyebrow(b.get("title"))}{paragraphs(b.get("body", []))}'
        '</aside>'
    )


@block("table")
def _table(b, page, root):
    head = "".join(f"<th>{esc(h)}</th>" for h in b.get("head", []))
    rows = "".join(
        "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>"
        for row in b.get("rows", [])
    )
    title = eyebrow(b.get("eyebrow")) + (f'<h2>{esc(b["heading"])}</h2>' if b.get("heading") else "")
    return (
        f'<section class="section reveal">{title}'
        f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div></section>'
    )


@block("faq")
def _faq(b, page, root):
    items = "".join(
        f'<details class="faq-item"><summary>{esc(i.get("q", ""))}</summary><p>{inline(i.get("a", ""))}</p></details>'
        for i in b.get("items", [])
    )
    head = eyebrow(b.get("eyebrow")) + (f'<h2>{esc(b["heading"])}</h2>' if b.get("heading") else "")
    return f'<section class="section reveal">{head}<div class="faq">{items}</div></section>'


@block("figure")
def _figure(b, page, root):
    src = b["src"]
    if not src.startswith("http"):
        src = root + src
    cap = f'<figcaption>{esc(b.get("caption", ""))}</figcaption>' if b.get("caption") else ""
    return (
        f'<figure class="figure reveal"><img src="{attr(src)}" alt="{attr(b.get("alt", b.get("caption", "")))}" loading="lazy">'
        f"{cap}</figure>"
    )


@block("console")
def _console(b, page, root):
    lines = "".join(f"<p><span class=\"prompt\">$</span> {esc(line)}</p>" for line in b.get("lines", []))
    return f'<section class="section reveal"><div class="console">{lines}</div></section>'


@block("timeline")
def _timeline(b, page, root):
    entries = "".join(
        '<article class="entry reveal">'
        f'<p class="eyebrow">{esc(i.get("label", ""))}</p>'
        f'<h3>{esc(i.get("title", ""))}</h3>'
        f'<p>{inline(i.get("text", ""))}</p>'
        + (f'<p class="entry-tag">{esc(i["tag"])}</p>' if i.get("tag") else "")
        + "</article>"
        for i in b.get("items", [])
    )
    head = eyebrow(b.get("eyebrow")) + (f'<h2>{esc(b["heading"])}</h2>' if b.get("heading") else "")
    return f'<section class="section reveal">{head}<div class="timeline">{entries}</div></section>'


@block("tiles")
def _tiles(b, page, root):
    items = []
    for i in b.get("items", []):
        style = ""
        if i.get("image"):
            src = i["image"] if i["image"].startswith("http") else root + i["image"]
            style = f' style="background-image:linear-gradient(transparent,rgba(0,0,0,.82)),url(\'{attr(src)}\')"'
        span = f' class="tile tile-wide"' if i.get("wide") else ' class="tile"'
        items.append(
            f"<article{span}{style}><h3>{esc(i.get('title', ''))}</h3><p>{inline(i.get('text', ''))}</p></article>"
        )
    head = eyebrow(b.get("eyebrow")) + (f'<h2>{esc(b["heading"])}</h2>' if b.get("heading") else "")
    return f'<section class="section reveal">{head}<div class="tiles">{"".join(items)}</div></section>'


@block("records")
def _records(b, page, root):
    items = "".join(
        '<article class="record reveal">'
        f'<span class="record-label">{esc(i.get("label", ""))}</span>'
        f'<h3>{esc(i.get("title", ""))}</h3><p>{inline(i.get("text", ""))}</p>'
        + (f'<p class="record-link">{render_link(page, i["link"], i["link"].get("label", "open"), "arrow")}</p>' if i.get("link") else "")
        + "</article>"
        for i in b.get("items", [])
    )
    head = eyebrow(b.get("eyebrow")) + (f'<h2>{esc(b["heading"])}</h2>' if b.get("heading") else "")
    return f'<section class="section reveal">{head}<div class="records">{"".join(items)}</div></section>'


@block("links")
def _links(b, page, root):
    items = "".join(
        f'<li>{render_link(page, i, i.get("label", ""), "arrow")}'
        + (f'<span>{inline(i["note"])}</span>' if i.get("note") else "")
        + "</li>"
        for i in b.get("items", [])
    )
    head = eyebrow(b.get("eyebrow")) + (f'<h2>{esc(b["heading"])}</h2>' if b.get("heading") else "")
    return f'<section class="section reveal">{head}<ul class="link-list">{items}</ul></section>'


@block("raw")
def _raw(b, page, root):
    return b.get("html", "")


@block("room")
def _room(b, page, root):
    """Illustrated room scene with a lamp that can be switched on."""
    scene = b.get("scene", "chair")
    props = {
        "chair": '<div class="window"><span>weather outside: undecided</span></div>'
                 '<div class="chair" aria-hidden="true"><div class="chair-back"></div><div class="chair-seat"></div>'
                 '<div class="chair-leg left"></div><div class="chair-leg right"></div></div>'
                 '<div class="lamp" aria-hidden="true"><div class="shade"></div><div class="stem"></div><div class="foot"></div></div>',
        "plant": '<div class="window"><span>the glass is keeping a secret</span></div>'
                 '<div class="plant" aria-hidden="true"><div class="pot"></div><div class="leaf a"></div>'
                 '<div class="leaf b"></div><div class="leaf c"></div></div>'
                 '<div class="lamp" aria-hidden="true"><div class="shade"></div><div class="stem"></div><div class="foot"></div></div>',
        "shelf": '<div class="window"><span>outside is a rumour</span></div>'
                 '<div class="shelf" aria-hidden="true"><div class="book b1"></div><div class="book b2"></div>'
                 '<div class="book b3"></div><div class="book b4"></div></div>'
                 '<div class="lamp" aria-hidden="true"><div class="shade"></div><div class="stem"></div><div class="foot"></div></div>',
        "desk": '<div class="window"><span>daylight, on loan</span></div>'
                '<div class="desk" aria-hidden="true"><div class="desk-top"></div><div class="desk-leg left"></div>'
                '<div class="desk-leg right"></div><div class="desk-paper"></div></div>'
                '<div class="lamp" aria-hidden="true"><div class="shade"></div><div class="stem"></div><div class="foot"></div></div>',
        "door": '<div class="window"><span>there is weather in the hall</span></div>'
                '<div class="door" aria-hidden="true"><div class="door-frame"></div><div class="door-knob"></div></div>'
                '<div class="lamp" aria-hidden="true"><div class="shade"></div><div class="stem"></div><div class="foot"></div></div>',
        "mirror": '<div class="window"><span>reflected sky, delayed</span></div>'
                  '<div class="mirror-prop" aria-hidden="true"><div class="mirror-glass"></div></div>'
                  '<div class="lamp" aria-hidden="true"><div class="shade"></div><div class="stem"></div><div class="foot"></div></div>',
    }
    return (
        f'<section class="room-scene reveal" data-scene aria-label="{attr(b.get("label", "A quiet illustrated room"))}">'
        f'{props.get(scene, props["chair"])}'
        f'<p class="room-note">{esc(b.get("note", ""))}</p></section>'
    )


@block("ritual")
def _ritual(b, page, root):
    items = "".join(
        '<button class="ritual" type="button"><span class="number">{n:02d}</span>'
        f'<span><strong>{esc(i.get("title", ""))}</strong><small>{inline(i.get("text", ""))}</small></span>'
        '<i>not yet</i></button>'
        for n, i in enumerate(b.get("items", []), start=1)
    )
    return f'<section class="section reveal"><div class="ritual-list">{items}</div></section>'


# --------------------------------------------------------------- page shell

def nav_html(page: dict, root: str) -> str:
    current = page.get("wing")
    links = []
    for wing in SITE["wings"]:
        members = sorted((p for p in PAGES if p.get("wing") == wing["id"]), key=lambda p: p.get("order", 0))
        if not members:
            continue
        target = members[0]
        active = ' class="active" aria-current="page"' if wing["id"] == current else ""
        links.append(f'<a href="{attr(root + page_path(target))}"{active}>{esc(wing["label"])}</a>')
    return f'<nav class="sitenav" aria-label="Wings">{"".join(links)}</nav>'


def palette_html(page: dict, root: str) -> str:
    return (
        '<dialog class="palette" data-palette aria-label="Search Yoph">'
        '<form method="dialog" class="palette-form">'
        '<label class="sr-only" for="palette-input">Search pages</label>'
        '<input id="palette-input" type="search" placeholder="Search the site — try “room”, “ritual”, “glossary”" autocomplete="off" data-palette-input>'
        '<button type="button" class="btn ghost" data-palette-close aria-label="Close search">esc</button>'
        '</form>'
        '<ul class="palette-results" data-palette-results></ul>'
        '<p class="palette-hint">↑ ↓ to move · enter to open · esc to close</p>'
        '</dialog>'
    )


def footer_html(page: dict, root: str) -> str:
    wings = []
    for wing in SITE["wings"]:
        members = sorted((p for p in PAGES if p.get("wing") == wing["id"]), key=lambda p: p.get("order", 0))
        if members:
            wings.append(
                f'<div><p class="footer-head">{esc(wing["label"])}</p>'
                + "".join(
                    f'<a href="{attr(root + page_path(m))}">{esc(m.get("short") or m["title"])}</a>'
                    for m in members[:6]
                )
                + "</div>"
            )
    utility = "".join(f'<a href="{attr(root + u["href"])}">{esc(u["label"])}</a>' for u in SITE["utility"])
    return (
        '<footer class="footer wrap">'
        '<div class="footer-grid">'
        + "".join(wings)
        + f'<div><p class="footer-head">Elsewhere</p>{utility}'
          '<button class="linkish" type="button" data-random>another door</button>'
          '<button class="linkish" type="button" data-shuffle-accent>repaint the room</button></div>'
        "</div>"
        f'<div class="footer-base"><p>© <span data-year></span> Yoph. {esc(SITE["year_note"])}</p>'
        f'<p>Built from content/pages · <a href="{attr(root)}docs/AUTHORING.md">how this site grows</a></p></div>'
        "</footer>"
    )


def hero_html(page: dict, root: str) -> str:
    kicker = page.get("kicker", "")
    wing = WINGS.get(page.get("wing", ""), {})
    kicker_line = f'{wing.get("label", "")} / {kicker}' if wing else kicker
    actions = []
    for a in page.get("actions", []):
        cls = "btn primary" if a.get("primary") else "btn"
        if a.get("page") or a.get("href"):
            actions.append(render_link(page, a, a.get("label", ""), cls))
        elif a.get("scroll"):
            actions.append(f'<a class="{cls}" href="#{attr(a["scroll"])}">{esc(a.get("label", ""))}</a>')
    action_html = f'<div class="actions reveal">{"".join(actions)}</div>' if actions else ""
    return (
        '<section class="hero">'
        f'<p class="kicker reveal">{esc(kicker_line)}</p>'
        f'<h1 class="reveal">{esc(page["title"])}</h1>'
        f'<p class="lede reveal">{inline(page.get("lede", ""))}</p>'
        f'{action_html}'
        "</section>"
    )


def feature_html(page: dict, root: str) -> str:
    f = page.get("feature")
    if not f:
        return ""
    src = f["src"] if f["src"].startswith("http") else root + f["src"]
    link = ""
    if f.get("link"):
        link = render_link(page, f["link"], f["link"].get("label", "open"), "btn")
    return (
        '<section class="feature-card reveal">'
        f'<figure><img src="{attr(src)}" alt="{attr(f.get("alt", f.get("caption", "")))}" loading="lazy">'
        f'<figcaption>{esc(f.get("caption", ""))}</figcaption></figure>'
        f'<div>{eyebrow(f.get("eyebrow"))}<h2>{esc(f.get("title", ""))}</h2>'
        f'<p>{inline(f.get("text", ""))}</p>{link}</div></section>'
    )


def pager_html(page: dict, root: str) -> str:
    wing = page.get("wing")
    if not wing:
        return ""
    siblings = sorted((p for p in PAGES if p.get("wing") == wing), key=lambda p: p.get("order", 0))
    idx = siblings.index(page)
    prev_p = siblings[idx - 1] if idx > 0 else None
    next_p = siblings[idx + 1] if idx + 1 < len(siblings) else None
    if not (prev_p or next_p):
        return ""
    parts = ['<nav class="pager" aria-label="Wing navigation">']
    if prev_p:
        parts.append(
            f'<a class="pager-link" href="{attr(href_to(page, {"page": prev_p["slug"]}))}">'
            f'<span class="pager-dir">← previous</span><span class="pager-title">{esc(prev_p.get("short") or prev_p["title"])}</span></a>'
        )
    else:
        parts.append("<span></span>")
    if next_p:
        parts.append(
            f'<a class="pager-link next" href="{attr(href_to(page, {"page": next_p["slug"]}))}">'
            f'<span class="pager-dir">next →</span><span class="pager-title">{esc(next_p.get("short") or next_p["title"])}</span></a>'
        )
    parts.append("</nav>")
    return "".join(parts)


def related_html(page: dict, root: str) -> str:
    slugs = page.get("related", [])
    if not slugs:
        return ""
    items = []
    for slug in slugs:
        target = BY_SLUG.get(slug)
        if not target:
            continue
        items.append(
            f'<li><a href="{attr(href_to(page, {"page": slug}))}">'
            f'<span class="rel-title">{esc(target.get("short") or target["title"])}</span>'
            f'<span class="rel-note">{esc(target.get("lede", ""))[:120]}</span></a></li>'
        )
    return (
        '<section class="section reveal"><p class="eyebrow">keep walking</p>'
        f'<ul class="related">{"".join(items)}</ul></section>'
    )


LAYOUTS = {"editorial", "notebook", "poster", "terminal", "split", "gallery", "dossier", "atelier", "atlas", "almanac"}


def layout_wrap(page: dict, hero: str, body: str) -> str:
    layout = page.get("layout", "editorial")
    if layout not in LAYOUTS:
        raise SystemExit(f"{page['slug']}: unknown layout {layout!r}")
    if layout == "split":
        return f'<div class="split"><div class="split-left">{hero}</div><div class="split-right">{body}</div></div>'
    if layout in {"editorial", "notebook", "dossier", "almanac"}:
        return f'{hero}<div class="stack">{body}</div>'
    return f'{hero}{body}'


def render_page(page: dict) -> str:
    root = root_of(page)
    body = "".join(BLOCKS[b["type"]](b, page, root) for b in page.get("blocks", []))
    body += related_html(page, root) + pager_html(page, root)
    main = layout_wrap(page, hero_html(page, root), feature_html(page, root) + body)
    accent = page.get("accent", {})
    style = ";".join(f"--{k}:{v}" for k, v in accent.items())
    tone = page.get("tone")
    classes = f"layout-{page.get('layout', 'editorial')} wing-{page.get('wing', 'none')}"
    if tone:
        classes += f" tone-{tone}"
    if page.get("body_class"):
        classes += " " + page["body_class"]
    title = f'{page["title"]} / Yoph' if page.get("slug") != "index" else "Yoph / threshold"
    canonical = SITE["base_url"] + page_path(page)
    og_image = page.get("og_image")
    og_image_tag = ""
    if og_image:
        src = og_image if og_image.startswith("http") else SITE["base_url"] + og_image
        og_image_tag = f'<meta property="og:image" content="{attr(src)}">'
    script = ""
    if page.get("script"):
        script = (
            '\n<script>\ndocument.addEventListener("DOMContentLoaded", () => {\n'
            + page["script"].strip()
            + '\n});\n</script>'
        )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{attr(page.get("description") or page.get("lede", ""))}">
<meta name="theme-color" content="{attr(accent.get("glow", "#8d7aff"))}">
<link rel="canonical" href="{attr(canonical)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{attr(page["title"])}">
<meta property="og:description" content="{attr(page.get("description") or page.get("lede", ""))}">
{og_image_tag}
<link rel="stylesheet" href="{root}styles.css">
<script defer src="{root}script.js"></script>
</head>
<body id="top" class="{classes}" style="{style}">
<div class="progress" data-progress aria-hidden="true"></div>
<header class="sitebar wrap">
<a class="brand" href="{root}index.html">yo<span>ph</span></a>
{nav_html(page, root)}
<div class="bar-tools">
<button class="btn ghost" type="button" data-palette-open>Search <kbd>⌘K</kbd></button>
</div>
</header>
<div class="signalbar wrap">
<span class="signal">{esc(page.get("kicker", ""))}</span>
<span class="crumb">{esc(WINGS.get(page.get("wing", ""), {}).get("label", ""))}</span>
</div>
<main class="wrap page-main">
{main}
</main>
{footer_html(page, root)}
{palette_html(page, root)}
<script type="application/json" data-site-root>{json.dumps(root)}</script>{script}
</body>
</html>
"""


# ------------------------------------------------------------ auto pages

def auto_library(page: dict, root: str) -> list[dict]:
    groups = []
    for wing in SITE["wings"]:
        members = sorted((p for p in PAGES if p.get("wing") == wing["id"]), key=lambda p: p.get("order", 0))
        if not members:
            continue
        items = [
            {
                "label": m.get("short") or m["title"],
                "title": m["title"],
                "text": m.get("description") or m.get("lede", ""),
                "link": {"page": m["slug"], "label": "read →"},
            }
            for m in members
        ]
        groups.append({"type": "records", "eyebrow": wing["label"], "heading": wing["blurb"], "items": items})
    return groups


def auto_atlas(page: dict, root: str) -> list[dict]:
    items = []
    for wing in SITE["wings"]:
        members = sorted((p for p in PAGES if p.get("wing") == wing["id"]), key=lambda p: p.get("order", 0))
        for m in members:
            items.append(
                f'<a class="node" href="{attr(href_to(page, {"page": m["slug"]}))}">'
                f'<span class="node-wing">{esc(wing["label"])}</span>'
                f'<span class="node-title">{esc(m.get("short") or m["title"])}</span></a>'
            )
    return [{"type": "raw", "html": '<section class="section reveal"><p class="eyebrow">every door, drawn as a dot</p>'
                                     f'<div class="atlas">{"".join(items)}</div></section>'}]


AUTO = {"library": auto_library, "atlas": auto_atlas}


def expand_auto(page: dict) -> dict:
    kind = page.get("auto")
    if not kind:
        return page
    if kind not in AUTO:
        raise SystemExit(f"{page['slug']}: unknown auto block {kind!r}")
    page = dict(page)
    page["blocks"] = page.get("blocks", []) + AUTO[kind](page, "")
    return page


# ---------------------------------------------------------------- pipeline

def load_pages() -> list[dict]:
    pages = []
    for path in sorted(PAGE_SOURCE.glob("*.json")):
        try:
            page = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise SystemExit(f"{path.name}: invalid JSON — {exc}")
        page.setdefault("slug", path.stem)
        if page["slug"] in BY_SLUG:
            raise SystemExit(f"duplicate slug: {page['slug']}")
        page["_source"] = path.name
        pages.append(page)
    return pages


def build() -> list[Path]:
    global PAGES, BY_SLUG
    loaded = load_pages()
    # Auto pages (library, atlas) read every other page, so register them first.
    PAGES = loaded
    BY_SLUG = {p["slug"]: p for p in loaded}
    PAGES = [expand_auto(p) for p in loaded]
    BY_SLUG = {p["slug"]: p for p in PAGES}
    written = []
    for page in PAGES:
        out = ROOT / page_path(page)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_page(page).replace("{{pages}}", str(len(PAGES))), encoding="utf-8")
        written.append(out)

    index = []
    for page in PAGES:
        text = " ".join(re.findall(r"[A-Za-z][A-Za-z'-]+", json.dumps(page.get("blocks", []))))
        index.append({
            "slug": page["slug"],
            "title": page["title"],
            "short": page.get("short", page["title"]),
            "kicker": page.get("kicker", ""),
            "wing": WINGS.get(page.get("wing", ""), {}).get("label", ""),
            "tags": page.get("tags", []),
            "href": page_path(page),
            "text": text[:1200],
        })
    (ROOT / "search-index.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")

    urls = "".join(
        f"<url><loc>{esc(SITE['base_url'] + page_path(p))}</loc></url>" for p in PAGES
    )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + "</urlset>\n",
        encoding="utf-8",
    )
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: " + SITE["base_url"] + "sitemap.xml\n", encoding="utf-8"
    )

    generated = {p.resolve() for p in written}
    for folder in ("pages", "games"):
        for stale in (ROOT / folder).glob("*.html"):
            if stale.resolve() not in generated:
                stale.unlink()
    return written


def check(written: list[Path]) -> int:
    problems = []
    for path in written:
        text = path.read_text(encoding="utf-8")
        for match in re.finditer(r'(?:href|src)="([^"#?]+)"', text):
            target = match.group(1)
            if target.startswith(("http", "mailto:", "data:", "//")):
                continue
            resolved = (path.parent / target).resolve()
            if not resolved.exists():
                problems.append(f"{path.relative_to(ROOT)} → missing {target}")
    for problem in problems:
        print("  !", problem)
    print(f"checked {len(written)} pages · {len(problems)} broken reference(s)")
    return len(problems)


if __name__ == "__main__":
    files = build()
    print(f"built {len(files)} pages")
    if "--check" in sys.argv:
        sys.exit(1 if check(files) else 0)
