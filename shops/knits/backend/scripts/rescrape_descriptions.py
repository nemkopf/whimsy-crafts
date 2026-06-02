#!/usr/bin/env python3
"""
Re-scrape eBay descriptions for all products and store them with proper
line breaks (\n within a section, \n\n between sections).

The old extract_description() joined all lines with spaces and cut at 12
lines, losing structure, section headers, and the size/materials sections.
This script fetches the full description from the eBay listing iframe and
stores it as multi-line text that the frontend renders correctly.

Usage:
    # From shops/knits/backend:
    python scripts/rescrape_descriptions.py           # all products
    python scripts/rescrape_descriptions.py prod_062  # single product

Progress is saved after every product.
"""

import re, json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

JSON_FILE  = Path("scripts/scraped_products.json")
FILTER_ID  = sys.argv[1] if len(sys.argv) > 1 else None

SKIP_PHRASES = {
    "dreamynewold", "welcome to", "all sales are final",
    "thank you", "happy shopping", "ask all questions",
    "please, see my other listings",
}


def load_products() -> list:
    with open(JSON_FILE, encoding="utf-8") as f:
        return json.load(f)

def save_products(products: list):
    JSON_FILE.write_text(
        json.dumps(products, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def extract_description(page) -> str:
    """
    Pull the description from the eBay listing iframe and return it with
    \n for line breaks and \n\n for section breaks.
    """
    try:
        frame = page.frame_locator("iframe[src*='ebaydesc']").first
        text  = frame.locator("body").inner_text(timeout=8000)

        out = []
        for line in text.splitlines():
            stripped = line.strip()
            if any(s in stripped.lower() for s in SKIP_PHRASES):
                continue
            out.append(stripped)

        result = "\n".join(out).strip()
        # Collapse 3+ consecutive blank lines to one blank line
        result = re.sub(r'\n{3,}', '\n\n', result)
        return result
    except Exception as e:
        print(f"    description error: {e}")
        return ""


# ── main ──────────────────────────────────────────────────────────────────────

products = load_products()

targets = [p for p in products if p.get("ebay_url")]
if FILTER_ID:
    targets = [p for p in targets if p["id"] == FILTER_ID]

print(f"Re-scraping descriptions for {len(targets)} product(s)...")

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

    # Warm up so eBay doesn't block cold navigation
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
            time.sleep(3)   # give the description iframe time to load

            desc = extract_description(page)
            lines = desc.count('\n') + 1 if desc else 0
            print(f"    {lines} lines, {len(desc)} chars")
            if desc:
                product_map[prod_id]["description"] = desc
            else:
                print("    SKIP — empty description")

            save_products(list(product_map.values()))

        except Exception as e:
            print(f"    ERROR: {e}")
            save_products(list(product_map.values()))

    browser.close()

print(f"\nDone. Run seed_from_scraped.py and redeploy the frontend when ready.")
