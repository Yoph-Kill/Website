# Design system

Yoph is a dark building with lit rooms. The base is near-black, every page carries
its own three-colour accent, and the layouts are different rooms rather than
different skins. Nothing here is a theme switcher: the variety is per page, decided
when the page is written.

## Tokens

Defined once in `styles.css` and overridden per layout or per page.

| Token | Default | Used for |
|---|---|---|
| `--ink` | `#e9ecff` | body text |
| `--muted` | `#9aa3c9` | secondary text, paragraphs inside panels |
| `--faint` | `#6a7296` | labels, captions, hints |
| `--void` | `#07080f` | page background |
| `--panel` | `rgba(18,22,46,.62)` | cards, callouts, footers of blocks |
| `--line` | `rgba(151,167,255,.18)` | hairlines, borders |
| `--glow` | `#8d7aff` | primary accent, buttons, headings glow |
| `--hot` | `#ff6eb4` | secondary accent, numbers, quotes |
| `--acid` | `#b6ff78` | eyebrows, links, status text |
| `--radius` | `20px` | cards, panels, images |
| `--max` | `1180px` | content width |

Per page, `accent` in the JSON sets `--glow`, `--hot`, `--acid` as inline variables
on `<body>`. Never hard-code accent colours in components; always use the tokens.

## Type

- Sans (`--font-sans`): system UI stack. Body copy, UI, cards.
- Serif (`--font-serif`): Iowan/Palatino/Georgia. Editorial and almanac headings,
  pull quotes, drop caps.
- Mono (`--font-mono`): system mono. Kickers on notebook pages, consoles, labels,
  dossier record numbers, terminal layout.
- Display (`--font-display`): condensed grotesque/Impact stack. Poster headings only.

Scale is fluid: `h1` is `clamp(2.6rem, 7.4vw, 5.6rem)`, `h2` `clamp(1.7rem, 3.6vw, 2.9rem)`.
Body is 16px/1.65. Measure is capped at `68ch` (`78ch` for `prose-wide`).

## Layout intents

| Layout | Structural move | Accent temperature |
|---|---|---|
| editorial | left rule on the hero, drop cap on the first paragraph, callouts floated right | warm, literary |
| notebook | ruled background, underlined heading, prose blocks with coloured left rules | cool, diaristic |
| poster | cream paper, 12px black frame, rotated hero, hard shadows | hot, printed |
| terminal | mono everywhere, `>` before the title, scanlines, square corners | green, institutional |
| split | sticky left hero, right column of evidence, vertical seam | calm, observational |
| gallery | oversized title, 240px tile rows, images carry the page | bright, exhibition |
| dossier | top rule in `--hot`, monospace labels, dashed record rows | archival |
| atelier | warm brown-black, dashed 2px card borders, big numbers | workshop |
| atlas | dotted starfield, pill nodes, generous whitespace | night sky |
| almanac | sage paper, serif hero, double rule, calendar rhythm | daylight, seasonal |

Use at most one light layout (`poster`, `almanac`) per three pages, and never two
adjacent pages with the same layout inside a wing.

## Components

- `.card` — glass panel with a 3px accent strip that grows on hover. Tilt on pointer.
- `.stats` — hairline grid of big numbers.
- `.steps` — numbered procedure with hairline separators.
- `.quote` — serif pull quote with a `--hot` left border. Max 46ch.
- `.callout` — margin note promoted to a box, `--acid` left border.
- `.records` — two-column dossier rows: mono label + title/body.
- `.timeline` — gradient spine with dots and entry cards.
- `.tiles` — image tiles, `tile-wide` spans two columns.
- `.feature-card` — image + text card used under heroes.
- `.pager` — prev/next handshake, automatic per wing.
- `.palette` — `<dialog>` command palette, opened with ⌘K or `/`.
- `.room-scene` — CSS-only interiors: window, chair, plant, shelf, desk, door,
  mirror, lamp. `.lit` changes the lamp and the wall colour.

## Motion

Three motions only: reveal on scroll (18px rise, 0.7s), card tilt (max 3°), and
hover lift (2–4px). All of it is disabled under `prefers-reduced-motion`. The
background gradient drifts over 22 seconds; nothing else loops.

## Accessibility

- Every interactive element is a real `<button>`, `<a>`, `<input>` or `<details>`.
- Focus is visible (`:focus-visible` outline in `--acid`).
- Colour is never the only signal: status text always accompanies state changes.
- Contrast: body text on `--void` is ~13:1; muted text ~6:1. Accent colours are used
  for large text and borders, not for small body copy.
- The command palette is a `<dialog>` with a labelled input and keyboard navigation.
- Images require `alt`; decorative CSS shapes are `aria-hidden`.

## Do / don't

- Do give every page its own accent triple. Don't reuse a palette across a wing.
- Do let one layout dominate a page. Don't mix poster and terminal habits.
- Do keep paragraphs 2–4 sentences. Don't write walls of text.
- Do use the margin (callouts, quotes, notes). Don't centre-align body copy.
- Do keep the footer quiet. Don't add new global navigation without a wing.
