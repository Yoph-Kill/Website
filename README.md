# Yoph

A static site that behaves like a building: eight wings, sixty-seven rooms, one hum.

Every page is written by hand in `content/pages/*.json` and rendered by a single
Python file. There is no framework, no build tooling beyond `python3`, no tracking
and no accounts.

```bash
python3 build.py          # build the site
python3 build.py --check  # build and validate every link and asset
python3 -m http.server 12000
```

## Structure

| Path | What it is |
|---|---|
| `content/pages/` | the entire site, one JSON file per page |
| `content/site.json` | wings, utility links, base URL |
| `build.py` | the generator (stdlib only) |
| `styles.css` | the design system |
| `script.js` | shared behaviour: palette, reveal, local storage |
| `assets/` | images and audio |
| `docs/` | authoring, design and architecture notes |
| `tools/new-page.py` | scaffold a new page |

## Adding a page

Read [docs/AUTHORING.md](docs/AUTHORING.md). Short version:

```bash
python3 tools/new-page.py --slug room-06 --wing rooms --layout editorial --title "Room 06"
# write the blocks, then:
python3 build.py --check
```

The page appears automatically in the navigation, footer, library, map, search
index, sitemap and the pager for its wing.

## Deploying

Plain files. GitHub Pages serves the repository root; rebuild after content changes
so the generated HTML, sitemap and search index match.
