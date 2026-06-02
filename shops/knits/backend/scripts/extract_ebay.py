#!/usr/bin/env python3
"""
Batch-extract product data from saved eBay HTML files.

Run from the backend directory:
    python scripts/extract_ebay.py

Reads every *.html file in the ebay/ folder, extracts title / price /
description / color options, and prints a summary.  Edit the PRODUCTS
dict at the bottom to fill in anything that wasn't auto-detected, then
the output becomes the source of truth for seed_products.py.
"""

import re, html, json
from pathlib import Path

EBAY_DIR = Path(r"C:/Users/nemko/whimsy-crafts/shops/knits/ebay")


# ── helpers ──────────────────────────────────────────────────────────────────

def strip_tags(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", " ", s))

def clean(s: str) -> str:
    return re.sub(r"\s+", " ", strip_tags(s)).strip()

def find_desc_file(files_dir: Path):
    """Return the numbered item-description HTML (e.g. 383780662577.html)."""
    for f in files_dir.glob("*.html"):
        if f.stem.isdigit():
            return f
    return None

def extract_price(text: str):
    m = re.search(r"US \$(\d[\d,]*\.\d\d)", text)
    return float(m.group(1).replace(",", "")) if m else None

def remove_noise_blocks(html_text: str) -> str:
    """Strip <script>, <style>, and browser-extension tags entirely."""
    html_text = re.sub(r"<script[^>]*>.*?</script>", " ", html_text, flags=re.DOTALL | re.IGNORECASE)
    html_text = re.sub(r"<style[^>]*>.*?</style>", " ", html_text, flags=re.DOTALL | re.IGNORECASE)
    html_text = re.sub(r"<grammarly[^>]*>.*?</grammarly[^>]*>", " ", html_text, flags=re.DOTALL | re.IGNORECASE)
    return html_text

def extract_description(desc_html: str) -> str:
    """Pull readable sentences from the seller description iframe."""
    text = remove_noise_blocks(desc_html)
    raw = strip_tags(text)
    lines = [re.sub(r"\s+", " ", l).strip() for l in raw.splitlines() if len(l.strip()) > 8]
    skip = {"DreamyNewOld", "Welcome to", "All sales are final",
            "Thank you", "Happy Shopping", "ask all questions", "Please, see"}
    lines = [l for l in lines if not any(s.lower() in l.lower() for s in skip)]
    return " ".join(lines[:8]).strip()

def extract_colors_from_desc(desc_html: str):
    """Look for 'Pick the Color: X or Y' style lines — strip tags first."""
    text = clean(remove_noise_blocks(desc_html))
    m = re.search(r"Pick the [Cc]olor[^:]*:\s*([^\n]{4,120})", text)
    if m:
        raw = m.group(1)
        parts = [p.strip().rstrip(".") for p in re.split(r"\s+or\s+|,\s*", raw)]
        return [p for p in parts if p and len(p) < 50]
    return []

def extract_colors_from_variations(main_html: str):
    """eBay embeds selected variation labels in the HTML like: selectedIvory or selectedOatmeal."""
    # eBay writes selected option as a CSS class like "selectedIvory" or "selected Oatmeal Marled"
    vals = re.findall(r'">selected([A-Z][A-Za-z ]{1,30})<', main_html)
    vals2 = re.findall(r'class="[^"]*selected[^"]*"[^>]*>([A-Z][A-Za-z][A-Za-z0-9 /\-]{1,35})<', main_html)
    combined = vals + vals2
    seen = set()
    out = []
    for v in combined:
        v = v.strip()
        if v in seen or not v:
            continue
        seen.add(v)
        out.append(v)
    return out[:12]


# ── per-file extraction ───────────────────────────────────────────────────────

results = []

for html_file in sorted(EBAY_DIR.glob("*.html")):
    files_dir = EBAY_DIR / (html_file.stem + "_files")

    main_html = html_file.read_text(encoding="utf-8", errors="ignore")

    desc_file = find_desc_file(files_dir) if files_dir.exists() else None
    desc_html = desc_file.read_text(encoding="utf-8", errors="ignore") if desc_file else ""

    # title: strip " | eBay" suffix
    title_m = re.search(r"<title>([^<]+)</title>", main_html, re.IGNORECASE)
    title = re.sub(r"\s*[|_]\s*eBay\s*$", "", title_m.group(1)).strip() if title_m else html_file.stem

    price    = extract_price(main_html)
    desc     = extract_description(desc_html) if desc_html else "(no description file)"
    colors_d = extract_colors_from_desc(desc_html)
    colors_v = extract_colors_from_variations(main_html)

    # best image: s-l1600.webp first, then s-l500.webp
    images = []
    for pat in ["s-l1600.webp", "s-l500.webp", "s-l500.jpg"]:
        img = files_dir / pat
        if img.exists():
            images.append(str(img))
            break

    entry = {
        "file": html_file.name,
        "title": title,
        "price": price,
        "description_preview": desc[:200],
        "colors_from_desc": colors_d,
        "colors_from_variations": colors_v[:8],
        "best_image": images[0] if images else None,
    }
    results.append(entry)

# ── print summary ─────────────────────────────────────────────────────────────

for i, r in enumerate(results, 1):
    print(f"\n{'='*60}")
    print(f"[{i:02d}] {r['title'][:70]}")
    print(f"     Price : ${r['price']}")
    def p(s): return s.encode("ascii", "replace").decode()
    print(f"     Colors(desc)  : {r['colors_from_desc']}")
    print(f"     Colors(select): {r['colors_from_variations'][:5]}")
    print(f"     Image : {Path(r['best_image']).name if r['best_image'] else 'MISSING'}")
    print(f"     Desc  : {p(r['description_preview'][:120])}...")
