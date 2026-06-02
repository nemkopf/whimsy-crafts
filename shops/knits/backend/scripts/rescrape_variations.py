#!/usr/bin/env python3
"""
Re-scrape color and size variations for all products.

eBay uses a custom listbox component (div[data-testid*="x-msku"]) rather than
native <select> elements. The old scraper only checked select.listbox and missed
these, so most products have empty colors/sizes arrays.

Usage:
    python scripts/rescrape_variations.py           # all products
    python scripts/rescrape_variations.py prod_061  # single product

Progress is saved after every product.
"""

import json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

JSON_FILE = Path("scripts/scraped_products.json")
FILTER_ID = sys.argv[1] if len(sys.argv) > 1 else None


def load_products():
    with open(JSON_FILE, encoding="utf-8") as f:
        return json.load(f)

def save_products(products):
    JSON_FILE.write_text(
        json.dumps(products, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def extract_variations(page):
    colors, sizes = [], []
    try:
        for block in page.locator('[data-testid*="x-msku"]').all():
            labels    = [el.inner_text(timeout=1000).strip().lower()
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
    # Fallback: native <select> (older listings)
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


# ── main ──────────────────────────────────────────────────────────────────────

products  = load_products()
targets   = [p for p in products if p.get("ebay_url")]
if FILTER_ID:
    targets = [p for p in targets if p["id"] == FILTER_ID]

print(f"Re-scraping variations for {len(targets)} product(s)...")

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=False, slow_mo=100)
    context = browser.new_context(user_agent=(
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ))
    page = context.new_page()

    print("Warming up session...")
    page.goto("https://www.ebay.com", wait_until="domcontentloaded")
    time.sleep(2)

    product_map = {p["id"]: p for p in products}

    for prod in targets:
        prod_id = prod["id"]
        url     = prod["ebay_url"]
        print(f"\n  {prod_id}  {url[-50:]}")

        try:
            page.goto(url, wait_until="domcontentloaded")
            time.sleep(3)

            colors, sizes = extract_variations(page)
            print(f"    colors: {colors}")
            print(f"    sizes:  {sizes}")

            if colors:
                product_map[prod_id]["colors"] = colors
            if sizes and sizes != ["One Size"]:
                product_map[prod_id]["sizes"] = sizes

            save_products(list(product_map.values()))

        except Exception as e:
            print(f"    ERROR: {e}")
            save_products(list(product_map.values()))

    browser.close()

print("\nDone. Run seed_from_scraped.py and redeploy the frontend.")
