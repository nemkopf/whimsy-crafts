#!/usr/bin/env python3
"""
Use Claude vision to map each color variant to its gallery photo index.

For products with multiple colors, each gallery photo usually shows one specific
color variant (plus sometimes a group shot of all variants).  This script sends
every image to Claude and asks which color it matches.

Result is stored as color_images: {"Blue Striped": 3, ...} in scraped_products.json
(values are 0-based image array indices).

Usage:
    python scripts/analyze_color_images.py           # all multi-color products
    python scripts/analyze_color_images.py prod_042  # single product

Requires ANTHROPIC_API_KEY in environment (or .env).
"""

import anthropic, base64, json, sys, pathlib
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

JSON_FILE = Path("scripts/scraped_products.json")
IMG_DIR   = Path(r"C:\Users\nemko\whimsy-crafts\shops\knits\frontend\public\images\products")
FILTER_ID = sys.argv[1] if len(sys.argv) > 1 else None

client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY from env


def load_image_b64(img_path: str) -> str | None:
    """Return base64-encoded image data for a /images/products/xxx.webp path."""
    fname = img_path.split("/")[-1]
    fpath = IMG_DIR / fname
    if not fpath.exists():
        return None
    return base64.standard_b64encode(fpath.read_bytes()).decode()


def ask_claude_which_color(img_b64: str, colors: list[str], img_index: int) -> str:
    """
    Ask Claude which color variant (or 'all') this photo shows.
    Returns one of the color names, 'all', or 'unknown'.
    """
    color_list = ", ".join(f'"{c}"' for c in colors)
    prompt = (
        f"This is product photo #{img_index + 1}. "
        f"The product comes in these color variants: {color_list}. "
        "Which single color variant does this specific photo primarily show? "
        "If the photo shows multiple variants together or all at once, reply with 'all'. "
        "Reply with ONLY the exact color name from the list, or 'all', nothing else."
    )
    resp = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=50,
        messages=[{
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/webp",
                        "data": img_b64,
                    },
                },
                {"type": "text", "text": prompt},
            ],
        }],
    )
    return resp.content[0].text.strip().strip('"')


def build_color_images(product: dict) -> dict[str, int]:
    colors = product.get("colors", [])
    images = product.get("images", [])
    if len(colors) < 2 or not images:
        return {}

    print(f"  colors: {colors}")
    color_images: dict[str, int] = {}

    for i, img_path in enumerate(images):
        b64 = load_image_b64(img_path)
        if not b64:
            print(f"    [{i}] image file not found: {img_path}")
            continue

        result = ask_claude_which_color(b64, colors, i)
        print(f"    [{i}] → {result!r}")

        if result in colors and result not in color_images:
            color_images[result] = i
        # 'all' → skip (stays as default image 0)

    return color_images


# ── main ────────────────────────────────────────────────────────────────────

with open(JSON_FILE, encoding="utf-8") as f:
    products = json.load(f)

targets = [p for p in products if len(p.get("colors", [])) >= 2]
if FILTER_ID:
    targets = [p for p in targets if p["id"] == FILTER_ID]

print(f"Analyzing color→image mapping for {len(targets)} product(s)…\n")

product_map = {p["id"]: p for p in products}

for prod in targets:
    print(f"\n{prod['id']}  {prod['name'][:60]}")
    color_images = build_color_images(prod)
    print(f"  result: {color_images}")
    product_map[prod["id"]]["color_images"] = color_images

# Save
JSON_FILE.write_text(
    json.dumps(list(product_map.values()), indent=2, ensure_ascii=False),
    encoding="utf-8",
)
print("\nDone. Run seed_from_scraped.py and redeploy.")
