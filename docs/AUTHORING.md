# Authoring Yoph

Everything on this site is generated from JSON files in `content/pages/`. You never
edit HTML by hand: you add a page file, run the builder, and the page appears in the
navigation, the library, the map, the search index, the sitemap and the pager.

- [Quick start](#quick-start)
- [Anatomy of a page](#anatomy-of-a-page)
- [Blocks reference](#blocks-reference)
- [Layouts](#layouts)
- [Tones](#tones)
- [Adding a page in five steps](#adding-a-page-in-five-steps)
- [Adding a whole wing](#adding-a-whole-wing)
- [Interactive pages](#interactive-pages)
- [Links, pagers and related pages](#links-pagers-and-related-pages)
- [Images and assets](#images-and-assets)
- [Validation and troubleshooting](#validation-and-troubleshooting)
- [Voice checklist](#voice-checklist)

## Quick start

```bash
python3 build.py          # regenerate the whole site
python3 build.py --check  # regenerate, then verify every internal link and image
python3 -m http.server 12000   # preview at http://localhost:12000
```

The builder is a single Python 3 file with no dependencies. It reads
`content/site.json` and every `content/pages/*.json`, writes `index.html`,
`pages/*.html`, `games/*.html`, `404.html`, `weather.html`, `sitemap.xml`,
`robots.txt` and `search-index.json`.

## Anatomy of a page

One file per page, named after its slug: `content/pages/room-04.json`.

```json
{
  "slug": "room-04",
  "title": "The Lights Are On For A Reason That Remains Private",
  "short": "Room 04",
  "kicker": "handmade room / 04",
  "lede": "One or two sentences that set the temperature.",
  "description": "The meta description. Also used in the library and the search index.",
  "layout": "terminal",
  "tone": "tape",
  "wing": "rooms",
  "order": 50,
  "accent": { "glow": "#5da8ff", "hot": "#ff9b68", "acid": "#dcff8c" },
  "tags": ["room", "desk", "paper"],
  "actions": [
    { "label": "Open the word processor", "page": "word", "primary": true },
    { "label": "Visit room 03", "page": "room-03" }
  ],
  "blocks": [ ... ]
}
```

| Field | Required | Notes |
|---|---|---|
| `slug` | yes | Unique. Other pages link to it with `{"page": "<slug>"}`. Defaults to the filename. |
| `title` | yes | The `<h1>` and the page title. Sentence case, no exclamation marks. |
| `short` | no | Label used in the footer, pager and search results. Defaults to `title`. |
| `kicker` | no | Small uppercase line above the title and in the header bar. Format: `category / note`. |
| `lede` | yes | One or two sentences under the title. Also the meta description fallback. |
| `description` | no | Meta description, library entry, search result. Write it as a standalone sentence. |
| `layout` | yes | One of `editorial`, `notebook`, `poster`, `terminal`, `split`, `gallery`, `dossier`, `atelier`, `atlas`, `almanac`. See [Layouts](#layouts). |
| `tone` | no | `orbit`, `confetti`, `sticker`, `tape`, `bubble`, `zigzag`. Small decorative variations. |
| `wing` | no | One of the ids in `content/site.json`. Controls nav, footer, pager, library and map. Leave out for pages that should not be listed (e.g. 404). |
| `order` | no | Sort order inside the wing. Steps of 10 leave room to insert later. |
| `accent` | yes | `glow`, `hot`, `acid` hex colours. Every page should feel like its own room. |
| `tags` | no | Search keywords. |
| `actions` | no | Buttons under the lede: `{label, page|href|scroll, primary}`. |
| `feature` | no | A large image card: `{src, alt, caption, eyebrow, title, text, link}`. |
| `blocks` | yes | The body. See below. |
| `script` | no | Page-local JavaScript, wrapped in `DOMContentLoaded` automatically. |
| `path` | no | Output path. Defaults to `pages/<slug>.html`. Use for `index.html`, `404.html`, `weather.html`, `games/*.html`. |
| `auto` | no | `library` or `atlas`: appends a generated index of every page. |
| `related` | no | Array of slugs for the “keep walking” cards at the bottom. |

## Blocks reference

Blocks are rendered in order. Every block accepts `type` plus the fields below.
Headings and eyebrows are optional everywhere they appear.

### `prose`

The workhorse. Paragraphs accept `**bold**`, `*italic*` and `` `code` ``.

```json
{
  "type": "prose",
  "eyebrow": "survey / first attempt",
  "heading": "We tried to draw a map. The door moved.",
  "body": ["First paragraph.", "Second paragraph."],
  "wide": false
}
```

### `cards`

```json
{
  "type": "cards",
  "eyebrow": "currently in service",
  "heading": "Four doors",
  "items": [
    {
      "eyebrow": "01 / interior",
      "title": "The handmade rooms",
      "text": "Six interiors with one idea each.",
      "link": { "page": "room-00", "label": "knock →" }
    }
  ]
}
```

### `stats`

```json
{ "type": "stats", "items": [{ "value": "8", "label": "wings" }] }
```

### `steps`

Numbered procedure. Good for instructions and manifestos.

```json
{
  "type": "steps",
  "eyebrow": "procedure",
  "heading": "Entering, in four steps",
  "items": [{ "title": "Arrive without an agenda.", "text": "The building can detect one." }]
}
```

### `list`

```json
{
  "type": "list",
  "eyebrow": "house rules",
  "heading": "Four rules",
  "items": [{ "title": "Keep the distinction soft.", "text": "It is not x." }]
}
```

### `quote`

```json
{ "type": "quote", "text": "A door is a wall that has agreed to a compromise.", "cite": "plaque" }
```

### `callout`

A margin note promoted to a box.

```json
{ "type": "callout", "title": "maintenance note", "body": ["The portal was repainted in 2026."] }
```

### `table`

```json
{
  "type": "table",
  "eyebrow": "catalogue",
  "heading": "Availability, not price",
  "head": ["Object", "Stock", "Acquisition"],
  "rows": [["Badge", "unlimited", "notice it"]]
}
```

### `faq`

Renders as `<details>` elements.

```json
{
  "type": "faq",
  "heading": "Questions",
  "items": [{ "q": "How much does this cost?", "a": "The store does not accept currency." }]
}
```

### `figure`

```json
{ "type": "figure", "src": "assets/profile-hero.png", "caption": "portrait / found surface" }
```

### `console`

Monospace output with `$` prompts. Use for terminal-layout pages.

```json
{ "type": "console", "lines": ["status: operational", "exit: none"] }
```

### `timeline`

```json
{
  "type": "timeline",
  "eyebrow": "chronology",
  "items": [
    { "label": "high pressure", "title": "The door appeared indoors.", "text": "It was not locked.", "tag": "still happening" }
  ]
}
```

### `tiles`

Image tiles. `image` is optional; `wide` spans two columns.

```json
{
  "type": "tiles",
  "eyebrow": "the wall",
  "items": [{ "title": "portrait", "text": "Arrived before the wall.", "image": "assets/profile-hero.png" }]
}
```

### `records`

Tabular records with a monospace label column. The workhorse for dossiers,
glossaries and catalogues.

```json
{
  "type": "records",
  "items": [
    { "label": "A-01", "title": "The first version of the store", "text": "Had prices.", "link": { "page": "store", "label": "see →" } }
  ]
}
```

### `links`

A list of doors with a note each. Accepts `page` (internal slug) or `href` (external).

```json
{
  "type": "links",
  "heading": "Five ways out",
  "items": [{ "href": "https://x.com/Yoph_Helpline", "label": "X", "note": "short and luminous" }]
}
```

### `room`

The illustrated interior. `scene` is one of `chair`, `plant`, `shelf`, `desk`,
`door`, `mirror`. Pair it with a light switch in a `raw` block:

```json
{ "type": "room", "scene": "chair", "label": "A quiet room", "note": "the chair says: sit down" }
```

### `ritual`

A checklist that the shared script makes interactive.

```json
{
  "type": "ritual",
  "items": [{ "title": "Put the important object slightly to the left.", "text": "Notice the space." }]
}
```

Then add a readout with `data-ritual-result`, `data-ritual-counter` and
`data-ritual-reset` (see `rituals.json`).

### `raw`

Escape hatch for markup that blocks cannot express: tool interfaces, canvases,
generated containers. Use it sparingly and keep the classes consistent.

```json
{ "type": "raw", "html": "<div data-endless class=\"stack\"></div>" }
```

## Layouts

Each layout is a different room. Pick by temperature, not by content type.

| Layout | Feel | Best for |
|---|---|---|
| `editorial` | serif display, drop cap, left rule | essays, manifestos, long thoughts |
| `notebook` | ruled paper, mono eyebrows | field notes, logs, letters |
| `poster` | cream paper, heavy uppercase display | loud one-off pages, print pieces |
| `terminal` | black and green mono, prompts, scanlines | manuals, status pages, games |
| `split` | sticky left column, scrolling right | instrument pages, hubs |
| `gallery` | image-forward, tall tiles | exhibitions, video walls |
| `dossier` | tabular records, hairline rules | archives, glossaries, indexes |
| `atelier` | warm workshop, dashed cards | tools, benches, inventories |
| `atlas` | navy sky, pill nodes | maps, constellations, link fields |
| `almanac` | sage paper, calendar rhythm | calendars, seasonal logs |

Two layouts are light (`poster`, `almanac`) and two are near-black (`terminal`,
`atlas`). Alternate them across a wing so the building does not feel uniform.

## Tones

Tones are cheap decoration on top of a layout: `orbit` (glow on the title),
`confetti` (irregular card radii), `sticker` (a rotated stamp), `tape` (a strip of
tape), `bubble` (fully round cards), `zigzag` (dashed rules). Use at most one per
page, and skip it when the layout is already distinctive.

## Adding a page in five steps

1. Copy the closest existing page:
   `cp content/pages/room-03.json content/pages/room-06.json`
2. Change `slug` (must match the filename), `title`, `short`, `kicker`, `lede`,
   `description`, `tags`, `order` and `accent`.
3. Pick a `layout` and `tone` that differ from its neighbours in the wing.
4. Rewrite the `blocks`. Aim for 400–800 words and at least three block types.
   Do not reuse another page's paragraphs; the building notices.
5. Run `python3 build.py --check`. The page is now in the nav, footer, library,
   map, sitemap and search index. Add it to a wing's `related` lists if it deserves
   more than one route in.

Scaffold a blank page instead of copying:

```bash
python3 tools/new-page.py --slug room-06 --wing rooms --layout editorial --title "Room 06"
```

## Adding a whole wing

Wings live in `content/site.json`:

```json
{ "id": "weather", "label": "Weather", "blurb": "What the sky is doing to the room." }
```

Then give pages `"wing": "weather"`. The nav, footer, library, map and pagers pick
it up automatically. Keep wings to 3–8 pages; a wing with one page looks like a
mistake, and a wing with twenty stops being a room.

## Interactive pages

Page scripts run after the shared script, inside `DOMContentLoaded`, so
`window.yoph` is available:

```js
const saved = window.yoph.store.read('planner:tasks', []); // localStorage, namespaced
window.yoph.store.write('planner:tasks', tasks);
window.yoph.root;      // "../" or "" — prefix for fetches
window.yoph.searchIndex(); // promise of the search index
```

Rules:

- No dependencies, no build step, no external requests except the weather API.
- Everything that persists goes in `localStorage` under a `yoph:` key. Nothing is
  uploaded, and pages that store data say so in a callout.
- Wrap nothing in `DOMContentLoaded` yourself; the builder already does it.
- Prefer `data-*` hooks over classes for behaviour, so the CSS stays free.
- Use the shared helpers where they exist: `data-room-light`, `data-ritual-*`,
  `data-clock`, `data-utc`, `[data-random]`.

## Links, pagers and related pages

- Internal links: `{ "page": "slug" }`. The builder resolves the relative path, so
  a page in `pages/` can link to a page in `games/` without thinking about `../`.
- External links: `{ "href": "https://..." }`. They open in a new tab.
- Pagers are automatic: prev/next inside the page's wing, ordered by `order`.
- `related` renders the “keep walking” cards. Use two or three slugs, ideally from
  other wings, so the building stays connected.

## Images and assets

Assets live in `assets/` (renamed from `Website Assets`). Reference them from
content as `assets/File.png`; the builder prefixes the correct relative path.
Always give `alt` text. Prefer existing images over adding new ones, and keep new
files under ~500 KB.

## Validation and troubleshooting

`python3 build.py --check` reports:

- invalid JSON, with the file name and parse position
- duplicate slugs
- unknown `layout` or block `type`
- unknown `page` link targets
- missing files referenced by `href`/`src`

Other things to watch:

- **A page appears in the wrong place.** It is ordered by `wing` + `order`. If it
  is missing from the library, it has no `wing`.
- **The footer link list is long.** The footer shows the first six pages of each
  wing; reorder with `order` rather than editing the footer.
- **Mojibake.** All files are UTF-8. If you see `â€”`, the file was saved as
  Latin-1. Re-save as UTF-8; the builder never transcodes.
- **A script does nothing.** Check the browser console. A missing element throws
  before later lines run, so query elements defensively at the top.

## Voice checklist

Before saving a page, read it once for these:

1. Does the first sentence avoid defining the thing? Definitions close a page.
2. Is there one concrete object (chair, lamp, shelf, badge, bus, page, glass)?
3. Does the page change temperature two-thirds of the way down: explanation to
   evidence, or claim to object?
4. Is one sentence deliberately unfinished?
5. Does the last link point somewhere other than where you came from?
6. Are there zero exclamation marks, zero “amazing”, zero “unlock”, zero “journey”?
7. Would you say this sentence out loud to a person in a room?
