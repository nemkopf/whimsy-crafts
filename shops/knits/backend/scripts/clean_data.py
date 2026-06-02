#!/usr/bin/env python3
"""
Clean up existing scraped_products.json in place:

  1. Descriptions
     - Strip "NEW " / "New " prefix from first line
     - Remove lines that mention shipping, saving, or condition
     - Collapse 3+ consecutive blank lines to one
     - Strip leading/trailing blank lines from each product

  2. Details (item specifics table)
     - Remove "Condition" key (goes without saying)
     - Remove any shipping-related keys

Run from shops/knits/backend:
    python scripts/clean_data.py
"""

import json, re, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

JSON_FILE = Path("scripts/scraped_products.json")

# ── patterns to strip from description lines ────────────────────────────────

SHIPPING_RE = re.compile(
    r"(combine.?ship|shipping cost|save \$|you save|free ship|postage|"
    r"i do ship|dispatch|handling fee|additional pair|shipping discount)",
    re.IGNORECASE,
)

CONDITION_RE = re.compile(r"^(new|new item|condition)[:\s]*$", re.IGNORECASE)

# Details keys to drop
DROP_DETAIL_KEYS = {"condition", "item condition"}


def clean_description(text: str) -> str:
    if not text:
        return text

    lines = text.splitlines()

    # Strip "NEW " / "New " from the very first non-empty line
    for i, line in enumerate(lines):
        if line.strip():
            lines[i] = re.sub(r"^NEW\s+", "", line, flags=re.IGNORECASE)
            break

    cleaned = []
    for line in lines:
        stripped = line.strip()
        # Drop shipping mentions
        if SHIPPING_RE.search(stripped):
            continue
        # Drop standalone condition/new lines
        if CONDITION_RE.match(stripped):
            continue
        cleaned.append(stripped)

    result = "\n".join(cleaned)
    # Collapse ALL blank lines — scraped descriptions have \n\n between every
    # single line; we want compact text with no visual gaps.
    # Real section breaks (\n\n) can be added back via the admin editor.
    result = re.sub(r"\n{2,}", "\n", result)
    # Strip leading/trailing whitespace
    result = result.strip()
    return result


def clean_details(details: dict) -> dict:
    return {
        k: v for k, v in details.items()
        if k.lower().strip() not in DROP_DETAIL_KEYS
        and not SHIPPING_RE.search(k)
    }


# ── main ────────────────────────────────────────────────────────────────────

with open(JSON_FILE, encoding="utf-8") as f:
    products = json.load(f)

changed = 0
for p in products:
    orig_desc    = p.get("description", "")
    orig_details = p.get("details", {})

    new_desc    = clean_description(orig_desc)
    new_details = clean_details(orig_details)

    if new_desc != orig_desc or new_details != orig_details:
        p["description"] = new_desc
        p["details"]     = new_details
        changed += 1
        print(f"  {p['id']}  desc_lines={new_desc.count(chr(10))+1 if new_desc else 0}"
              f"  dropped_keys={set(orig_details)-set(new_details)}")

with open(JSON_FILE, "w", encoding="utf-8") as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

print(f"\nDone — cleaned {changed} products.")
