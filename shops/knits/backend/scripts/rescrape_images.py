#!/usr/bin/env python3
"""
Re-scrape gallery images for all products using the fixed DOM approach.

What was broken: the old regex [A-Za-z0-9_\-]+ missed ~ in eBay gallery
hashes (e.g. go8AAeSwBxxp6~34), so the scraper silently picked up images
from unrelated page sections instead of the product gallery.

Fix: use div[data-testid="grid-container"] img — eBay's filmstrip DOM —
which contains exactly the product gallery photos, labeled "Picture N of N".

Usage:
    # From shops/knits/backend:
    python scripts/rescrape_images.py              # re-scrape all products
    python scripts/rescrape_images.py prod_062     # single product

Progress is saved after every product.
"""

import re, json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

JSON_FILE = Path("scripts/scraped_products.json")
IMG_DIR   = Path(r"C:\Users\nemko\whimsy-crafts\shops\knits\frontend\public\images\products")
IMG_DIR.mkdir(parents=True, exist_ok=True)

HASH_RE = re.compile(r'/images/g/([A-Za-z0-9_\-~]+)/')

FILTER_ID = sys.argv[1] if len(sys.argv) > 1 else None


def load_products() -> list:
    with open(JSON_FILE, encoding="utf-8") as f:
        return json.load(f)

def save_products(products: list):
    JSON_FILE.write_text(
        json.dumps(products, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def get_gallery_hashes(page) -> list[str]:
    """
    Return the gallery image hashes in order using the filmstrip DOM.
    Falls back to s-l140 HTML scan (minus seller avatar) if DOM gives nothing.
    """
    content = page.content()
    seen: set[str] = set()
    hashes: list[str] = []

    # PRIMARY: filmstrip grid container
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
    except Exception as e:
        print(f"    DOM failed: {e}")

    # FALLBACK: s-l140 CDN URLs in page source
    if not hashes:
        print("    DOM gave 0 — scanning HTML for s-l140 URLs")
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

    return hashes


def download_gallery(page, product_id: str, hashes: list[str]) -> list[str]:
    """Download s-l1600 for each hash; return list of /images/products/... paths."""
    saved = []
    for i, img_hash in enumerate(hashes):
        url    = f"https://i.ebayimg.com/images/g/{img_hash}/s-l1600.webp"
        suffix = "" if i == 0 else f"_{i + 1}"
        fname  = f"{product_id}{suffix}.webp"
        dest   = IMG_DIR / fname
        try:
            response = page.request.get(url, timeout=15000)
            if response.ok:
                dest.write_bytes(response.body())
                saved.append(f"/images/products/{fname}")
            else:
                print(f"    {fname}  HTTP {response.status}")
        except Exception as e:
            print(f"    {fname}  ERROR: {e}")
    return saved


def delete_old_images(product_id: str):
    """Remove previously saved images for this product."""
    for f in IMG_DIR.glob(f"{product_id}*.webp"):
        f.unlink()


# ── main ──────────────────────────────────────────────────────────────────────

products = load_products()

targets = [p for p in products if p.get("ebay_url")]
if FILTER_ID:
    targets = [p for p in targets if p["id"] == FILTER_ID]

print(f"Re-scraping images for {len(targets)} product(s)...")

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=False, slow_mo=150)
    context = browser.new_context(
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    )
    page = context.new_page()

    # Warm up the session so eBay doesn't block cold navigation
    print("Warming up session on eBay homepage...")
    page.goto("https://www.ebay.com", wait_until="domcontentloaded")
    time.sleep(2)

    product_map = {p["id"]: p for p in products}

    for prod in targets:
        prod_id = prod["id"]
        url     = prod["ebay_url"]
        print(f"\n  {prod_id}  {url[-50:]}")

        try:
            page.goto(url, wait_until="domcontentloaded")
            time.sleep(2)

            hashes = get_gallery_hashes(page)
            print(f"    gallery hashes: {len(hashes)}")

            if not hashes:
                print(f"    SKIP — no gallery hashes found")
                continue

            delete_old_images(prod_id)
            images = download_gallery(page, prod_id, hashes)
            print(f"    saved {len(images)} image(s)")

            product_map[prod_id]["images"] = images
            save_products(list(product_map.values()))   # checkpoint after every product

        except Exception as e:
            print(f"    ERROR: {e}")
            save_products(list(product_map.values()))

    browser.close()

print(f"\nDone. Review scraped_products.json, then run seed_from_scraped.py + redeploy.")
