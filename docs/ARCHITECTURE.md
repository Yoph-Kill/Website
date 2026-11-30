# Architecture

Yoph is a static site built from JSON by one Python file. There is no framework, no
package manager, no bundler and no server-side code. This is deliberate: the site
should still build in ten years with nothing but `python3`.

## Pipeline

```
content/site.json ─┐
                   ├─> build.py ─> index.html, pages/*.html, games/*.html,
content/pages/*.json ┘            404.html, weather.html, sitemap.xml,
                                  robots.txt, search-index.json
styles.css  (hand-written, served as-is)
script.js   (hand-written, served as-is)
assets/     (images and audio, served as-is)
```

`build.py` does five things:

1. **Load** `content/site.json` and every `content/pages/*.json`, validating JSON,
   slugs and layouts.
2. **Expand** auto pages: `library` (records of every page grouped by wing) and
   `atlas` (one node per page).
3. **Render** each page: shell, nav, hero, feature card, blocks, related, pager,
   footer, palette, page script.
4. **Emit** the site plus `search-index.json`, `sitemap.xml` and `robots.txt`.
5. **Check** (`--check`) every internal `href`/`src` against the filesystem.

## File map

```
build.py                 the generator (single file, stdlib only)
content/
  site.json              wings, utility links, base URL, footer copy
  pages/*.json           one file per page — the entire content of the site
docs/
  AUTHORING.md           how to add and write pages
  DESIGN.md              tokens, layouts, components, accessibility
  ARCHITECTURE.md        this file
  IDEAS.md               backlog of pages to add next
styles.css               design system (tokens, shell, components, layouts)
script.js                shared behaviour (reveal, tilt, palette, local storage)
assets/                  images and audio (was "Website Assets")
pages/                   generated HTML
games/                   generated game HTML
index.html, 404.html, weather.html   generated
search-index.json        generated search data
sitemap.xml, robots.txt  generated
tools/new-page.py        scaffold a new page JSON
legacy/                  the original PowerShell generator, kept for reference
```

## Why JSON content instead of Markdown

Pages are not documents; they are rooms with furniture. A page needs a layout, an
accent palette, a feature card, a set of blocks and sometimes a script. JSON
expresses that directly, and the block schema is documented and validated. Markdown
would flatten every page into the same shape, which is the opposite of the goal.

## Generated artefacts

- **`search-index.json`** — `slug`, `title`, `short`, `kicker`, `wing`, `tags`,
  `href` and up to 1200 characters of block text. Fetched lazily by the palette.
- **`sitemap.xml` / `robots.txt`** — built from `base_url` in `site.json`.
- **`library` page** — generated records, so new pages appear without edits.
- **`map` page** — generated nodes, grouped by wing.
- **Pagers** — computed from wing + order at build time.

## Deployment

The site is plain files; GitHub Pages serves it directly from the repository root.
To deploy: commit the generated HTML along with the content, or run `build.py` in a
Pages workflow. If the site moves to a different domain, update `base_url` in
`content/site.json` and rebuild so the sitemap and canonical URLs match.

Local preview:

```bash
python3 build.py
python3 -m http.server 12000
```

## Performance and privacy

- One CSS file, one JS file, no fonts downloaded, no analytics, no cookies.
- Images are lazy-loaded below the fold; the hero image is the only large asset.
- All interactive state lives in `localStorage` under `yoph:` keys. The only network
  requests are the optional weather calls to `api.open-meteo.com` and the local
  `search-index.json` fetch.
- The site works without JavaScript: every page is static HTML, and the only
  JavaScript-dependent features are the palette, the games, and the tools.

## Extending the generator

Add a block type by writing a function and registering it:

```python
@block("notice")
def _notice(b, page, root):
    return f'<aside class="callout reveal"><p>{inline(b["text"])}</p></aside>'
```

Add an auto page by extending `AUTO` with a function that returns a list of blocks.
Both are covered in `docs/AUTHORING.md`.
