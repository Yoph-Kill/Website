#!/usr/bin/env python3
"""Scaffold a new Yoph page.

    python3 tools/new-page.py --slug room-06 --wing rooms --layout editorial \
        --title "Room 06, the room that is a corridor"

Writes content/pages/<slug>.json and refuses to overwrite an existing page.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "content" / "pages"

PALETTES = [
    {"glow": "#8d7aff", "hot": "#ff6eb4", "acid": "#b6ff78"},
    {"glow": "#54d5c2", "hot": "#ff906b", "acid": "#e9ff91"},
    {"glow": "#6688ff", "hot": "#d06bff", "acid": "#9effd0"},
    {"glow": "#ff9f4d", "hot": "#ff5f91", "acid": "#dbff7a"},
    {"glow": "#7db3ff", "hot": "#fa7bce", "acid": "#baffdb"},
    {"glow": "#ffdf5d", "hot": "#ff6f9c", "acid": "#9df4ff"},
    {"glow": "#c27dff", "hot": "#6df1ff", "acid": "#e5ff83"},
    {"glow": "#74e0bd", "hot": "#f878b0", "acid": "#f3ff89"},
]

LAYOUTS = ["editorial", "notebook", "poster", "terminal", "split",
           "gallery", "dossier", "atelier", "atlas", "almanac"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a new Yoph page.")
    parser.add_argument("--slug", required=True, help="lowercase-with-hyphens")
    parser.add_argument("--title", required=True)
    parser.add_argument("--wing", default="", help="wing id from content/site.json")
    parser.add_argument("--layout", default="editorial", choices=LAYOUTS)
    parser.add_argument("--tone", default="",
                        choices=["", "orbit", "confetti", "sticker", "tape", "bubble", "zigzag"])
    parser.add_argument("--order", type=int, default=90)
    args = parser.parse_args()

    target = PAGES / f"{args.slug}.json"
    if target.exists():
        raise SystemExit(f"{target.relative_to(ROOT)} already exists; refusing to overwrite")

    site = json.loads((ROOT / "content" / "site.json").read_text(encoding="utf-8"))
    wings = {w["id"] for w in site["wings"]}
    if args.wing and args.wing not in wings:
        raise SystemExit(f"unknown wing {args.wing!r}; choose from {sorted(wings)}")

    page = {
        "slug": args.slug,
        "title": args.title,
        "short": args.title.split(",")[0],
        "kicker": f"{args.wing or 'page'} / draft",
        "lede": "One or two sentences that set the temperature of this page.",
        "description": "A standalone sentence for search results and the library.",
        "layout": args.layout,
        "wing": args.wing,
        "order": args.order,
        "accent": PALETTES[len(list(PAGES.glob('*.json'))) % len(PALETTES)],
        "tags": [args.slug.replace("-", " ")],
        "actions": [{"label": "Open the library", "page": "library", "primary": True}],
        "blocks": [
            {
                "type": "prose",
                "eyebrow": "draft / first paragraph",
                "heading": "Start with an object, not a definition.",
                "body": [
                    "Write 400 to 800 words. Put one concrete thing in the room before you explain anything.",
                    "Change the temperature two-thirds of the way down. Leave one sentence unfinished.",
                ],
            },
            {
                "type": "quote",
                "text": "A page is a room with the door left open.",
                "cite": "authoring note",
            },
            {
                "type": "callout",
                "title": "before publishing",
                "body": ["Run python3 build.py --check, then delete this block."],
            },
        ],
        "related": ["library"],
    }
    if args.tone:
        page["tone"] = args.tone

    target.write_text(json.dumps(page, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"created {target.relative_to(ROOT)}")
    print("next: rewrite the blocks, then run python3 build.py --check")


if __name__ == "__main__":
    main()
