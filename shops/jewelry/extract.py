#!/usr/bin/env python3
"""Extract product data from saved eBay HTML listings."""
import os, re, json
from pathlib import Path

EBAY_DIR = Path(__file__).parent / "ebay"

HTML_FILES = [
    "Handmade Strawberry Quartz Chrysoprase Bracelet Gemstone Jewelry Adjustable 7_ _ eBay.html",
    "OOAK Strawberry Quartz Bracelet Handmade Pink Gemstone Adjustable 6.5-7.25_ _ eBay.html",
    "Handmade Natural Amethyst Artisan Bracelet Purple Gemstone Adjustable 7-7.5_ _ eBay.html",
    "New Artisan Handmade Miyuki Seed Bead Blue Flower Bracelet Adjustable 7-7.5_ _ eBay.html",
    "NEW Handmade Purple Amethyst Cluster Earrings 925 Sterling Silver CZ Leverbacks _ eBay.html",
    "OOAK Artisan Cat Earrings Chrysoprase 925 Sterling Silver CZ Leverbacks Handmade _ eBay.html",
    "Handmade Freshwater Pearls Cluster Earrings 925 Sterling Silver CZ Leverbacks _ eBay.html",
    "New Handmade Artisan Fish Charm Stretch Bracelet Blue Aventurine Quartz Beads 7_ _ eBay.html",
    "New Handmade Miyuki Seed Bead Daisy Floral Woven Bracelet Adjustable 7_–7.5_ _ eBay.html",
]

def clean(s):
    return re.sub(r'\s+', ' ', s or '').strip()

def strip_tags(html):
    s = re.sub(r'<[^>]+>', ' ', html)
    s = re.sub(r'&nbsp;', ' ', s)
    s = re.sub(r'&amp;', '&', s)
    s = re.sub(r'&lt;', '<', s)
    s = re.sub(r'&gt;', '>', s)
    s = re.sub(r'&#\d+;', '', s)
    return re.sub(r'\s+', ' ', s).strip()

def parse_main_html(html_path: Path):
    text = html_path.read_text(encoding='utf-8', errors='replace')

    # --- Title ---
    title_m = re.search(r'<h1[^>]*x-item-title[^>]*>\s*<span[^>]*>(.*?)</span>', text, re.DOTALL)
    title = strip_tags(title_m.group(1)) if title_m else html_path.stem.split('_')[0].strip()

    # --- Price ---
    price_m = re.search(r'US \$([\d,\.]+)', text)
    price = float(price_m.group(1).replace(',','')) if price_m else 0.0

    # --- Item specifics ---
    specifics = {}
    spec_idx = text.lower().find('specifics')
    if spec_idx > 0:
        chunk = text[spec_idx-100:spec_idx+8000]
        labels = re.findall(r'ux-labels-values__labels[^>]*>.*?<span[^>]*class="ux-textspans"[^>]*>(.*?)</span>', chunk, re.DOTALL)
        values = re.findall(r'ux-labels-values__values[^>]*>.*?<span[^>]*class="ux-textspans"[^>]*>(.*?)</span>', chunk, re.DOTALL)
        for k, v in zip(labels, values):
            k = strip_tags(k)
            v = strip_tags(v)
            if k and v and k not in ('Condition',):
                specifics[k] = v

    # --- Images from _files folder ---
    files_dir = html_path.parent / (html_path.stem + "_files")
    images = []
    if files_dir.exists():
        webps = list(files_dir.glob("s-l*.webp"))
        big = sorted([p for p in webps if '1600' in p.name], key=lambda p: p.name)
        med = sorted([p for p in webps if '500' in p.name], key=lambda p: p.name)
        images = [p.name for p in (big + med)]

    return title, price, specifics, images, files_dir

def get_description(files_dir: Path) -> str:
    """Find the numbered HTML file that holds the seller's description."""
    if not files_dir.exists():
        return ""
    skip = {'tt.html', 'aframe.html', 'i.html', 'partnerpixels.html',
            'activityi.html', 'syncframe.html', 'container.html',
            'x-frame-16.html', 'syncframe.html'}
    for fname in sorted(files_dir.glob("*.html")):
        if fname.name in skip or fname.name.startswith('saved_resource'):
            continue
        if not re.match(r'^\d+\.html$', fname.name):
            continue
        try:
            content = fname.read_text(encoding='utf-8', errors='replace')
        except:
            continue
        if len(content) < 200 or len(content) > 100000:
            continue
        # Strip common JS preamble and HTML tags
        # Remove JS variable declarations and body style
        text = re.sub(r'\$\w+\s*=\s*new Date\(\)\.getTime\(\);\s*', '', content)
        text = re.sub(r'body\s*\{[^}]+\}', '', text)
        text = re.sub(r'\$\w+\s*=\s*"[^"]+"\s*', '', text)
        # Strip HTML tags
        text = strip_tags(text)
        # Remove remaining URL fragments
        text = re.sub(r'https?://\S+', '', text)
        text = text.strip()
        if len(text) > 100:
            return text
    return ""

results = []
for fname in HTML_FILES:
    path = EBAY_DIR / fname
    if not path.exists():
        print(f"MISSING: {fname}")
        continue

    title, price, specifics, images, files_dir = parse_main_html(path)
    description = get_description(files_dir)

    results.append({
        "file": fname,
        "title": title,
        "price": price,
        "description": description,
        "specifics": specifics,
        "images": images,
    })

    print(f"\n=== {title} ===")
    print(f"  Price: ${price}")
    print(f"  Images: {images}")
    print(f"  Specifics: {list(specifics.items())[:6]}")
    print(f"  Desc (first 400): {description[:400]!r}")

out_path = Path(__file__).parent / "extracted.json"
out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False))
print(f"\n\nWrote {out_path}")
