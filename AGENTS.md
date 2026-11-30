# AGENTS.md

Instructions for any agent or human working in this repository.

## What this is

Yoph is a static website that behaves like a building: eight wings, ~60 pages, one
shared design system. Every page is written by hand as JSON in `content/pages/` and
rendered by `build.py`. The generated HTML is committed so GitHub Pages can serve it.

## Commands

```bash
python3 build.py            # regenerate every page, sitemap and search index
python3 build.py --check    # same, then fail on broken links, images or slugs
python3 -m http.server 12000  # preview at http://localhost:12000
python3 tools/new-page.py --slug <slug> --wing <wing> --layout <layout> --title "<title>"
```

Always run `python3 build.py --check` before you finish. It must report
`0 broken reference(s)`.

## Golden rules

1. **Never hand-edit generated HTML** (`index.html`, `pages/*.html`, `games/*.html`,
   `404.html`, `weather.html`, `search-index.json`, `sitemap.xml`). Edit the JSON in
   `content/pages/` and rebuild.
2. **One page per JSON file.** The `slug` must match the filename.
3. **Every new page gets its own accent palette and a layout that differs from its
   neighbours.** Copying a layout is fine; copying a palette is not.
4. **Write real content.** No lorem ipsum, no placeholder paragraphs, no repeated
   copy across pages. 400–800 words, at least three block types.
5. **Do not add dependencies.** The build is Python 3 stdlib only; the front end is
   vanilla CSS and JS with no frameworks, fonts or CDNs.
6. **Do not add tracking, accounts, or network calls** beyond the existing
   Open-Meteo weather fetch and the local `search-index.json` fetch.
7. **Keep the tone.** Dry, warm, precise, slightly formal, never resolving. No
   exclamation marks, no marketing words, no emoji in page copy.

## Adding a page

Read `docs/AUTHORING.md` for the full schema. The short version:

1. Scaffold: `python3 tools/new-page.py --slug room-06 --wing rooms --layout editorial --title "Room 06"`
2. Rewrite `lede`, `description`, `tags`, `accent`, `order` and the `blocks`.
3. Add two or three `related` slugs from other wings.
4. Build and check.
5. The page is now in the nav, footer, library, map, sitemap, search index and the
   wing pager. No other file needs editing.

Wings are declared in `content/site.json`; a new wing needs an `id`, `label` and
`blurb`, then pages that reference the id.

## Layouts and blocks

Layouts: `editorial`, `notebook`, `poster`, `terminal`, `split`, `gallery`,
`dossier`, `atelier`, `atlas`, `almanac`. Blocks: `prose`, `cards`, `stats`,
`steps`, `list`, `quote`, `callout`, `table`, `faq`, `figure`, `console`,
`timeline`, `tiles`, `records`, `links`, `room`, `ritual`, `raw`.

Prefer structured blocks over `raw`. `raw` is for interactive interfaces only.

## Interactive pages

Page scripts live in the page's `"script"` field. The builder wraps them in
`DOMContentLoaded`, so `window.yoph` is available:

- `window.yoph.store.read(key, fallback)` / `.write(key, value)` — namespaced
  `localStorage`.
- `window.yoph.root` — relative prefix for fetches.
- `window.yoph.searchIndex()` — promise of the search index.

Shared behaviours already exist; reuse them instead of re-implementing:
`data-room-light` + `data-scene`, `.ritual` + `data-ritual-*`, `data-clock`,
`data-utc`, `[data-random]`, `[data-shuffle-accent]`.

## Style conventions

- CSS: tokens first (`--glow`, `--hot`, `--acid`, `--ink`, `--muted`, `--line`).
  Never hard-code an accent colour in a component. Layout-specific rules go under
  `.layout-<name>`.
- JS: vanilla, no globals beyond `window.yoph`, prefer `data-*` hooks, handle
  missing elements without throwing.
- Python: standard library, small functions, one `@block` registration per block
  type, and clear `SystemExit` messages for authoring mistakes.

## Content rules (the voice)

- Start with an object, not a definition.
- One concrete thing per page: a chair, a lamp, a shelf, a bus, a badge, a page.
- Change temperature two-thirds of the way down: explanation to evidence.
- Leave one sentence unfinished.
- The last link should point somewhere other than where the reader came from.
- Never explain the joke. Never sell anything.

## Verification checklist

- [ ] `python3 build.py --check` → 0 broken references
- [ ] New page appears in `pages/` and in the library
- [ ] Palette differs from neighbouring pages
- [ ] No duplicated paragraphs from other pages
- [ ] Mobile width (≤760px) has no horizontal scroll
- [ ] Interactive controls work without a server (localStorage only)

## File map

```
content/site.json      wings, utility links, base URL
content/pages/*.json   all page content
build.py               generator
styles.css             design system
script.js              shared behaviour
assets/                images and audio
docs/                  AUTHORING, DESIGN, ARCHITECTURE, IDEAS
tools/new-page.py      page scaffolder
legacy/                original PowerShell generator (do not use)
```

## Deployment

GitHub Pages serves the repository root. Commit both the content and the generated
output. If the domain changes, update `base_url` in `content/site.json` and rebuild.
