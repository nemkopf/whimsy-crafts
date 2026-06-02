#!/usr/bin/env python3
"""
Scrape all listings from an eBay seller and save product data to JSON.

Usage:
    # First-time setup (once):
    pip install playwright
    playwright install chromium

    # Run:
    python scripts/scrape_ebay.py dreamynewold "Hand Knit"
    python scripts/scrape_ebay.py dreamynewold          # all listings

Output:
    scripts/scraped_products.json  — review and edit, then run seed_products.py

Progress is saved after every product — safe to interrupt and resume.
Already-scraped products with images are skipped on resume.
Products with 0 images are re-attempted.

The browser window opens visibly so eBay doesn't detect automation.
"""

import re, json, sys, time
from collections import Counter
from pathlib import Path
from playwright.sync_api import sync_playwright

SELLER   = sys.argv[1] if len(sys.argv) > 1 else "dreamynewold"
KEYWORD  = sys.argv[2] if len(sys.argv) > 2 else "knit"
OUT_FILE = Path("scripts/scraped_products.json")
IMG_DIR  = Path(r"C:\Users\nemko\whimsy-crafts\shops\knits\frontend\public\images\products")

IMG_DIR.mkdir(parents=True, exist_ok=True)

# Only process listings whose title contains "hand knit" or "hand-knit"
# (case-insensitive). Matches: Hand Knit, Hand-Knit, Hand Knitted, Hand-Knitted, etc.
HANDMADE_RE = re.compile(r'hand[\s\-]?knit', re.IGNORECASE)

# Keys from eBay's specifics section that are UI chrome, not product data
NOISE_KEYS = {
    "hi! sign in or register",
    "shipping:", "shipping",
    "delivery:", "delivery",
    "returns:", "returns",
    "item price",
    "coupons",
}

def is_noise(key: str) -> bool:
    k = key.lower().strip()
    return (
        k in NOISE_KEYS
        or k.startswith("apply code")
        or k.startswith("you save")
    )


# ── checkpoint helpers ────────────────────────────────────────────────────────

def load_existing() -> dict:
    """Load previously scraped results keyed by ebay_url."""
    if not OUT_FILE.exists():
        return {}
    try:
        with open(OUT_FILE, encoding="utf-8") as f:
            return {p["ebay_url"]: p for p in json.load(f)}
    except Exception:
        return {}

def save_checkpoint(records: dict):
    """Write all records to JSON immediately."""
    products = list(records.values())
    OUT_FILE.write_text(
        json.dumps(products, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


# ── scraping helpers ──────────────────────────────────────────────────────────

def extract_price(page):
    try:
        text = page.locator(".x-price-primary span.ux-textspans").first.inner_text(timeout=3000)
        m = re.search(r"\$(\d[\d,]*\.\d\d)", text)
        if m:
            return float(m.group(1).replace(",", ""))
    except Exception:
        pass
    m = re.search(r"US \$(\d[\d,]*\.\d\d)", page.content())
    return float(m.group(1).replace(",", "")) if m else None


def extract_description(page):
    try:
        frame = page.frame_locator("iframe[src*='ebaydesc']").first
        text = frame.locator("body").inner_text(timeout=6000)
        skip = {
            "dreamynewold", "welcome to", "all sales are final",
            "thank you", "happy shopping", "ask all questions",
            "please, see my other listings",
        }
        out = []
        for line in text.splitlines():
            stripped = line.strip()
            # Drop seller boilerplate lines
            if any(s in stripped.lower() for s in skip):
                continue
            out.append(stripped)

        result = "\n".join(out).strip()
        # Collapse 3+ consecutive blank lines to one
        result = re.sub(r'\n{3,}', '\n\n', result)
        return result
    except Exception:
        return ""


def extract_specifics(page):
    specifics = {}
    try:
        labels = page.locator("dt.ux-labels-values__labels").all()
        values = page.locator("dd.ux-labels-values__values").all()
        for label_el, value_el in zip(labels, values):
            k = label_el.inner_text(timeout=2000).strip()
            v = value_el.inner_text(timeout=2000).strip()
            if k and v and not is_noise(k):
                specifics[k] = v
    except Exception:
        pass
    return specifics


def extract_variations(page):
    """
    Extract color and size variation options from eBay's custom listbox component.

    eBay renders each variation type (Color, Size) as a [role="listbox"] inside a
    [data-testid*="x-msku"] container.  The corresponding label text sits in a
    .btn__label element at the same position.  We zip labels with listboxes so
    listings that have BOTH Color and Size in one container are handled correctly.
    """
    colors, sizes = [], []
    try:
        for block in page.locator('[data-testid*="x-msku"]').all():
            labels   = [el.inner_text(timeout=1000).strip().lower()
                        for el in block.locator('.btn__label').all()]
            listboxes = block.locator('[role="listbox"]').all()

            for label, lb in zip(labels, listboxes):
                opts = [
                    el.get_attribute('data-sku-value-name') or ''
                    for el in lb.locator('[data-sku-value-name]').all()
                ]
                opts = [o.strip() for o in opts if o.strip()]
                if not opts:
                    continue
                if 'color' in label or 'colour' in label:
                    colors = opts
                elif 'size' in label:
                    sizes = opts
    except Exception:
        pass
    # Fallback: native <select> elements (older eBay listings)
    if not colors and not sizes:
        try:
            for sel in page.locator('select.listbox, select[class*="listbox"]').all():
                label   = (sel.get_attribute('aria-label') or '').lower()
                options = [
                    o.strip() for o in sel.locator('option').all_inner_texts()
                    if o.strip() and not o.strip().lower().startswith('select')
                ]
                if 'color' in label or 'colour' in label:
                    colors = options
                elif 'size' in label:
                    sizes = options
        except Exception:
            pass
    return colors, sizes


def download_images(page, product_id):
    """
    Extract gallery image URLs by querying the filmstrip DOM directly.

    Strategy (in order):
    1. DOM: query div[data-testid="grid-container"] img — these are exactly the
       gallery filmstrip thumbnails, labeled "Picture N of N".  Extract the image
       hash from each img src and download s-l1600.
    2. HTML scan for s-l140 CDN URLs — gallery thumbnails use s-l140.  Exclude
       any hash that also appears with s-l64 (seller avatar / tiny icons).
    3. Last resort: take the most-frequent hash in the page source.

    NOTE: eBay gallery photo hashes often contain '~' — the hash regex must
    include that character or the real product images will be missed entirely.
    """
    saved = []
    try:
        content = page.content()
        # eBay image hash characters: base64-url plus tilde
        HASH_RE = re.compile(r'/images/g/([A-Za-z0-9_\-~]+)/')

        seen: set[str] = set()
        hashes: list[str] = []

        # ── 1. DOM: filmstrip grid container ─────────────────────────────────
        try:
            thumb_imgs = page.locator('div[data-testid="grid-container"] img').all()
            for img in thumb_imgs:
                src = img.get_attribute('src') or img.get_attribute('data-src') or ''
                m = HASH_RE.search(src)
                if m:
                    h = m.group(1)
                    if h not in seen:
                        seen.add(h)
                        hashes.append(h)
        except Exception as dom_err:
            print(f"  DOM selector failed: {dom_err}")

        # ── 2. HTML scan: s-l140 CDN URLs (filmstrip size) ───────────────────
        if not hashes:
            print("  DOM gave 0 images — scanning HTML for s-l140 URLs")
            avatar_hashes = {
                m.group(1)
                for m in re.finditer(
                    r'https://i\.ebayimg\.com/images/g/([A-Za-z0-9_\-~]+)/s-l64\.',
                    content,
                )
            }
            for m in re.finditer(
                r'https://i\.ebayimg\.com/images/g/([A-Za-z0-9_\-~]+)/s-l140\.\w+',
                content,
            ):
                h = m.group(1)
                if h not in seen and h not in avatar_hashes:
                    seen.add(h)
                    hashes.append(h)

        # ── 3. Last resort: most-frequent hash ───────────────────────────────
        if not hashes:
            print("  no s-l140 found — using frequency fallback")
            raw_hashes = [
                m.group(1)
                for m in re.finditer(
                    r'https://i\.ebayimg\.com/images/g/([A-Za-z0-9_\-~]+)/s-l\d+\.',
                    content,
                )
            ]
            if raw_hashes:
                counts = Counter(raw_hashes)
                best = max(counts, key=counts.get)
                hashes = [best]

        if not hashes:
            return saved

        # ── download s-l1600 for each gallery hash ────────────────────────────
        for i, img_hash in enumerate(hashes):
            url = f"https://i.ebayimg.com/images/g/{img_hash}/s-l1600.webp"
            suffix = "" if i == 0 else f"_{i + 1}"
            fname = f"{product_id}{suffix}.webp"
            dest = IMG_DIR / fname
            try:
                response = page.request.get(url, timeout=15000)
                if response.ok:
                    dest.write_bytes(response.body())
                    saved.append(f"/images/products/{fname}")
            except Exception:
                pass

    except Exception as e:
        print(f"  image error: {e}")

    return saved


# ── main ──────────────────────────────────────────────────────────────────────

# Load any previously scraped data
existing = load_existing()
print(f"Loaded {len(existing)} previously scraped records from {OUT_FILE}")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, slow_mo=150)
    context = browser.new_context(
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    )
    page = context.new_page()

    # ── step 1: collect listing URLs ──────────────────────────────────────────
    store_url = (
        f"https://www.ebay.com/sch/{SELLER}/m.html?_ipg=60"
        + (f"&_nkw={KEYWORD.replace(' ', '+')}" if KEYWORD else "")
    )
    print(f"Opening seller page: {store_url}")
    page.goto(store_url, wait_until="domcontentloaded")
    time.sleep(2)

    links = []
    for a in page.locator("a[href*='/itm/']").all():
        href = a.get_attribute("href") or ""
        if "/itm/" not in href:
            continue
        href = href.split("?")[0]
        item_id = re.search(r"/itm/(\d+)", href)
        if not item_id or len(item_id.group(1)) < 9:
            continue
        if href not in links:
            links.append(href)

    print(f"Found {len(links)} listings")

    # Assign stable IDs: reuse existing ID if URL was seen before,
    # otherwise continue numbering from where existing left off.
    existing_url_to_id = {p["ebay_url"]: p["id"] for p in existing.values()}
    next_num = max(
        (int(p["id"].split("_")[1]) for p in existing.values()),
        default=0,
    ) + 1

    # ── step 2: visit each listing ────────────────────────────────────────────
    new_this_run = 0
    skipped = 0

    for url in links:
        # Assign / reuse product ID
        if url in existing_url_to_id:
            prod_id = existing_url_to_id[url]
        else:
            prod_id = f"prod_{next_num:03d}"
            next_num += 1

        # Skip if already scraped with images
        if url in existing and existing[url].get("images"):
            skipped += 1
            print(f"  skip  {prod_id}  (already has {len(existing[url]['images'])} images)  {url[-30:]}")
            continue

        item_id_m = re.search(r"/itm/(\d+)", url)
        ebay_id   = item_id_m.group(1) if item_id_m else prod_id

        print(f"\n  {prod_id}  {url}")
        try:
            page.goto(url, wait_until="domcontentloaded")
            time.sleep(2)

            title_el = page.locator("h1.x-item-title__mainTitle span").first
            title = title_el.inner_text(timeout=3000) if title_el else url

            # Skip non-handmade items
            if not HANDMADE_RE.search(title):
                print(f"    skip (not hand-knit): {title[:60]}")
                continue

            price         = extract_price(page)
            description   = extract_description(page)
            specifics     = extract_specifics(page)
            colors, sizes = extract_variations(page)
            images        = download_images(page, prod_id)

            product = {
                "id":           prod_id,
                "ebay_item_id": ebay_id,
                "ebay_url":     url,
                "name":         title.strip(),
                "category":     existing.get(url, {}).get("category", ""),
                "price":        price,
                "emoji":        existing.get(url, {}).get("emoji", ""),
                "description":  description,
                "details":      specifics,
                "sizes":        sizes or existing.get(url, {}).get("sizes", ["One Size"]),
                "colors":       colors or existing.get(url, {}).get("colors", []),
                "in_stock":     True,
                "images":       images,
            }

            existing[url] = product
            save_checkpoint(existing)   # ← save after every product
            new_this_run += 1

            print(f"    title    : {title[:60]}")
            print(f"    price    : ${price}")
            print(f"    specifics: {len(specifics)} fields")
            print(f"    images   : {len(images)} saved")

        except Exception as e:
            print(f"    ERROR: {e}")
            # Save what we have so far even on error
            save_checkpoint(existing)

    browser.close()

print(f"\nDone. Scraped {new_this_run} new/updated, skipped {skipped} already complete.")
print(f"Total in {OUT_FILE}: {len(existing)}")
print("\nNext steps:")
print("  1. Open scraped_products.json and fill in 'category' and 'emoji' for each product")
print("  2. Review 'description' and 'details' — edit as needed")
print("  3. Run seed_products.py")
