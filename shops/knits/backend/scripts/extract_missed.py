#!/usr/bin/env python3
"""Extract product data from the missed_from_ebay HTML files."""

import re, html, json
from pathlib import Path

EBAY_DIR = Path(r"C:/Users/nemko/whimsy-crafts/shops/knits/missed_from_ebay")


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", " ", s))

def clean(s):
    return re.sub(r"\s+", " ", strip_tags(s)).strip()

def remove_noise(h):
    h = re.sub(r"<script[^>]*>.*?</script>", " ", h, flags=re.DOTALL | re.IGNORECASE)
    h = re.sub(r"<style[^>]*>.*?</style>",   " ", h, flags=re.DOTALL | re.IGNORECASE)
    return h

def extract_price(text):
    m = re.search(r"US \$(\d[\d,]*\.\d\d)", text)
    return float(m.group(1).replace(",", "")) if m else None

def find_desc_file(files_dir):
    for f in files_dir.glob("*.html"):
        if f.stem.isdigit():
            return f
    return None

def extract_description(desc_html):
    text  = remove_noise(desc_html)
    raw   = strip_tags(text)
    lines = [re.sub(r"\s+", " ", l).strip() for l in raw.splitlines() if len(l.strip()) > 8]
    skip  = {"DreamyNewOld", "Welcome to", "All sales are final",
             "Thank you", "Happy Shopping", "ask all questions", "Please, see"}
    lines = [l for l in lines if not any(s.lower() in l.lower() for s in skip)]
    return "\n".join(lines[:15]).strip()

def extract_colors_from_desc(desc_html):
    text = clean(remove_noise(desc_html))
    m = re.search(r"Pick the [Cc]olor[^:]*:\s*([^\n]{4,120})", text)
    if m:
        raw   = m.group(1)
        parts = [p.strip().rstrip(".") for p in re.split(r"\s+or\s+|,\s*", raw)]
        return [p for p in parts if p and len(p) < 50]
    return []

def extract_colors_from_variations(main_html):
    vals  = re.findall(r'">selected([A-Z][A-Za-z ]{1,30})<', main_html)
    vals2 = re.findall(r'class="[^"]*selected[^"]*"[^>]*>([A-Z][A-Za-z][A-Za-z0-9 /\-]{1,35})<', main_html)
    seen, out = set(), []
    for v in vals + vals2:
        v = v.strip()
        if v and v not in seen:
            seen.add(v)
            out.append(v)
    return out[:12]

def extract_images(files_dir):
    imgs = []
    # prefer webp, then jpg
    for pat in ["s-l1600.webp", "s-l1600.jpg", "s-l500.webp", "s-l500.jpg"]:
        p = files_dir / pat
        if p.exists():
            imgs.append(p.name)
            break
    # numbered extras
    for f in sorted(files_dir.glob("s-l1600_*.webp")): imgs.append(f.name)
    for f in sorted(files_dir.glob("s-l1600_*.jpg")):  imgs.append(f.name)
    # also check for s-l500 numbered extras if no 1600 variants
    return imgs

def extract_item_specifics(main_html):
    """Pull eBay item-specifics table (Material, Country of Origin, etc.)"""
    block = re.search(
        r'<dl[^>]*viTabs_0[^>]*>(.*?)</dl>',
        main_html, re.DOTALL | re.IGNORECASE
    )
    if not block:
        return {}
    pairs = re.findall(
        r'<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>',
        block.group(1), re.DOTALL | re.IGNORECASE
    )
    return {clean(k): clean(v) for k, v in pairs if clean(k) and clean(v)}


print("=" * 70)
for i, html_file in enumerate(sorted(EBAY_DIR.glob("*.html")), 1):
    files_dir = EBAY_DIR / (html_file.stem + "_files")
    main_html = html_file.read_text(encoding="utf-8", errors="ignore")
    desc_file = find_desc_file(files_dir) if files_dir.exists() else None
    desc_html = desc_file.read_text(encoding="utf-8", errors="ignore") if desc_file else ""

    title_m = re.search(r"<title>([^<]+)</title>", main_html, re.IGNORECASE)
    title   = title_m.group(1).strip() if title_m else html_file.stem
    title   = re.sub(r"\s*\|\s*eBay\s*$", "", title).strip()

    price    = extract_price(main_html)
    desc     = extract_description(desc_html)
    colors_d = extract_colors_from_desc(desc_html)
    colors_v = extract_colors_from_variations(main_html)
    images   = extract_images(files_dir) if files_dir.exists() else []
    specifics = extract_item_specifics(main_html)

    def p(s): return s.encode("ascii", "replace").decode()

    print(f"\n[{i:02d}] {p(title[:72])}")
    print(f"     Price    : ${price}")
    print(f"     Colors D : {colors_d}")
    print(f"     Colors V : {colors_v[:8]}")
    print(f"     Images   : {images[:6]}")
    print(f"     Specifics: {dict(list(specifics.items())[:4])}")
    print(f"     Desc     :")
    for line in desc.splitlines()[:6]:
        print(f"       {p(line[:100])}")
