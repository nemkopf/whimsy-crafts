#!/usr/bin/env python3
"""
Upload images to S3 and seed the 9 missed products into DynamoDB.
Run from shops/knits/backend/:
    python scripts/seed_missed.py
"""

import boto3
import sys
import json
from decimal import Decimal
from pathlib import Path

BUCKET    = "knits.whimsy-crafts.com"
S3_PREFIX = "images/products"
TABLE     = "knits-products"
REGION    = "us-east-1"
BASE      = Path(r"C:/Users/nemko/whimsy-crafts/shops/knits/missed_from_ebay")

s3  = boto3.client("s3", region_name=REGION)
ddb = boto3.resource("dynamodb", region_name=REGION)
table = ddb.Table(TABLE)


# ── helper ────────────────────────────────────────────────────────────────────

def img(listing_stem, filename):
    """Return Path to an image inside a listing's _files folder."""
    return BASE / (listing_stem + "_files") / filename


def upload_images(product_id, sources):
    """
    Upload a list of local Path objects to S3.
    Returns the list of URL paths (/images/products/prod_XXX.webp …).
    sources[0] → prod_XXX.webp
    sources[1] → prod_XXX_2.webp
    sources[2] → prod_XXX_3.webp  etc.
    """
    paths = []
    for i, src in enumerate(sources):
        src = Path(src)
        if not src.exists():
            print(f"  ⚠  MISSING: {src}")
            continue
        suffix = src.suffix.lower()
        key    = f"{S3_PREFIX}/{product_id}.webp" if i == 0 \
                 else f"{S3_PREFIX}/{product_id}_{i + 1}.webp"
        # override extension only for non-webp to keep things uniform
        if suffix != ".webp":
            key = key.replace(".webp", suffix)

        ct_map = {".webp": "image/webp", ".jpg": "image/jpeg",
                  ".jpeg": "image/jpeg", ".png": "image/png"}
        content_type = ct_map.get(suffix, "image/webp")

        print(f"  ↑  {src.name}  →  {key}")
        s3.upload_file(
            str(src), BUCKET, key,
            ExtraArgs={"ContentType": content_type,
                       "CacheControl": "public, max-age=31536000, immutable"},
        )
        paths.append(f"/{key}")
    return paths


def seed(product):
    """Write product dict to DynamoDB (Decimal for price)."""
    item = {**product}
    item["price"] = Decimal(str(item["price"]))
    table.put_item(Item=item)
    print(f"  ✓  seeded {item['id']}  ({item['name']})")


# ── listing stems ─────────────────────────────────────────────────────────────

S = {
    "beanie_leaves": "Hand Knited Wool Beanie Winter Hat Ivory Beige Leaves Pattern Fold-Over Cuff _ eBay",
    "sweater_gray":  "NEW Hand Knit Superwash Merino Wool Blend SWEATER Shades of Gray S_M _ eBay",
    "beanie_xmas":   "NEW Hand Knitted 100% Pure Soft Wool Women's HAT BEANIE One Size Beige Christmas _ eBay",
    "beanie_hearts": "NEW Hand Knitted Pink Hearts Slouchy Beanie Hat 100% Wool OS Valentine's Day _ eBay",
    "scarf_set":     "NEW Hand Knitted Winter Gift SET Women's Snood SCARF & MITTENS OS Red Sparkle _ eBay",
    "socks_mohair":  "NEW Hand Knitted Wool_Mohair Women's Luxury Lounge Socks Size 7-9 _ eBay",
    "toy_bird":      "NEW Hand-Knited Wool Eco Friendly Rattling Toy Bird for Cats Kittens _ eBay",
    "toy_mouse":     "NEW Hand-Knitted Eco Friendly Wool Rattling Toy Mouse for Cats Kittens _ eBay",
    "beanie_catears":"NEW Womens Cat Ears Winter Beanie Cable Hat 100% Wool Hand Knitted OS Pink _ eBay",
}

# ── products ──────────────────────────────────────────────────────────────────

PRODUCTS = [
    {
        "id": "prod_064",
        "name": "Hand Knitted Wool Beanie — Ivory & Beige Leaves, Fold-Over Cuff",
        "category": "hats",
        "price": 45.00,
        "emoji": "🍂",
        "in_stock": True,
        "sizes": ["One Size"],
        "colors": [],
        "color_images": {},
        "details": {
            "Material":   "100% Wool",
            "Care":       "Hand wash warm, dry flat",
            "Fit":        "Fits head circumference 20–23\"",
        },
        "description": (
            "Hand knitted 100% wool chunky winter beanie — one of a kind. "
            "Crafted without a single seam in a beautiful asymmetric leaves pattern.\n"
            "The fold-over cuff keeps ears warm against cold winter wind. "
            "The crown features an intricate star pattern."
            "\n\n"
            "Quality & Materials\n"
            "100% Wool in Ivory & Beige. Hand wash warm, dry flat."
        ),
        "_images": [
            img(S["beanie_leaves"], "s-l1600.webp"),
            img(S["beanie_leaves"], "s-l500(1).webp"),
            img(S["beanie_leaves"], "s-l500(2).webp"),
            img(S["beanie_leaves"], "s-l500(3).webp"),
        ],
    },
    {
        "id": "prod_065",
        "name": "Hand Knit Merino Wool Blend Sweater — Shades of Gray",
        "category": "sweaters",
        "price": 95.00,
        "emoji": "🧶",
        "in_stock": True,
        "sizes": ["S/M"],
        "colors": [],
        "color_images": {},
        "details": {
            "Material":          "Superwash Merino Wool / Anti-Pilling Acrylic Blend",
            "Care":              "Hand wash cold, dry flat",
            "Length (back)":     "23.5\"",
            "Length (front)":    "19.5\"",
            "Width (underarm)":  "18\"",
            "Mock neck height":  "2.5\"",
        },
        "description": (
            "Hand knit women's sweater in soft superwash merino wool blend. "
            "Every stitch knitted with love and care — warm, breathable, and uniquely beautiful. "
            "Can be worn alone or layered over a long-sleeved shirt."
            "\n\n"
            "Features\n"
            "Pull-on style · Mock neck · Asymmetric hi/lo hem · Side slits · Cup sleeves"
            "\n\n"
            "Care\n"
            "Hand wash cold, dry flat to retain shape."
        ),
        "_images": [
            img(S["sweater_gray"], "s-l1600.webp"),
            img(S["sweater_gray"], "s-l500(1).webp"),
            img(S["sweater_gray"], "s-l500(2).webp"),
            img(S["sweater_gray"], "s-l500(3).webp"),
        ],
    },
    {
        "id": "prod_066",
        "name": "Hand Knitted Wool Beanie with Triple Pom Poms — Beige",
        "category": "hats",
        "price": 35.00,
        "emoji": "🎀",
        "in_stock": True,
        "sizes": ["One Size"],
        "colors": [],
        "color_images": {},
        "details": {
            "Material": "100% Pure Soft Wool",
            "Color":    "Beige Marled",
            "Care":     "Hand wash cool, dry flat",
        },
        "description": (
            "Hand knitted soft, warm winter beanie with 3 pom poms — "
            "fun, uniquely designed, and ready for gifting. One size."
            "\n\n"
            "Quality & Materials\n"
            "100% Pure Soft Wool in Beige Marled. Hand wash in cool water, dry flat."
        ),
        "_images": [
            img(S["beanie_xmas"], "s-l1600.webp"),
            img(S["beanie_xmas"], "s-l500(1).webp"),
            img(S["beanie_xmas"], "s-l500(2).webp"),
            img(S["beanie_xmas"], "s-l500(3).webp"),
        ],
    },
    {
        "id": "prod_067",
        "name": "Hand Knitted Merino Wool Slouchy Beanie — Pink Hearts",
        "category": "hats",
        "price": 35.00,
        "emoji": "🩷",
        "in_stock": True,
        "sizes": ["One Size"],
        "colors": [],
        "color_images": {},
        "details": {
            "Material": "100% Pure Soft Merino Wool",
            "Color":    "Pink & White",
            "Care":     "Hand wash cool, dry flat. Pom pom removable for washing.",
            "Fit":      "About 22\" head circumference",
        },
        "description": (
            "Hand knitted in 100% pure soft merino wool — a romantic slouchy beanie "
            "featuring an intricate jacquard hearts pattern and a removable soft pom pom. "
            "Crafted without a single seam. One of a kind."
            "\n\n"
            "Care\n"
            "Hand wash in cool water, dry flat. Pom pom is removable for washing."
        ),
        "_images": [
            img(S["beanie_hearts"], "s-l1600.webp"),
            img(S["beanie_hearts"], "s-l500(1).webp"),
            img(S["beanie_hearts"], "s-l500(2).webp"),
            img(S["beanie_hearts"], "s-l500(3).webp"),
        ],
    },
    {
        "id": "prod_068",
        "name": "Hand Knitted Snood Scarf & Mittens Set — Red Sparkle",
        "category": "accessories",
        "price": 25.00,
        "emoji": "🧤",
        "in_stock": True,
        "sizes": ["One Size"],
        "colors": [],
        "color_images": {},
        "details": {
            "Material":        "100% Soft Washable Acrylic",
            "Snood size":      "20\" circumference × 16\" wide",
            "Mittens length":  "11\" (wear cuffed or uncuffed)",
        },
        "description": (
            "Hand knitted gift set for women — soft, warm, cute, and versatile. "
            "Includes a snood scarf and a pair of longer-length mittens.\n"
            "The snood wraps cozily around the neck or doubles as a hood. "
            "Beautiful red color with a touch of festive sparkle. Perfect gift idea!"
            "\n\n"
            "Materials & Dimensions\n"
            "100% Soft Washable Acrylic. "
            "Snood: 20\" circumference × 16\" wide. "
            "Mittens: 11\" long, can be worn cuffed or uncuffed."
        ),
        "_images": [
            img(S["scarf_set"], "s-l1600.webp"),
            img(S["scarf_set"], "s-l500(1).webp"),
            img(S["scarf_set"], "s-l500(2).webp"),
            img(S["scarf_set"], "s-l500(3).webp"),
        ],
    },
    {
        "id": "prod_069",
        "name": "Hand Knitted Wool & Mohair Luxury Lounge Socks",
        "category": "socks",
        "price": 25.00,
        "emoji": "🧦",
        "in_stock": True,
        "sizes": ["7–9"],
        "colors": ["Berry Patch"],
        "color_images": {},
        "details": {
            "Material": "80% Wool, 20% Mohair",
            "Care":     "Hand wash cool, hang to dry",
            "Length":   "About 8.5\" heel to toe",
        },
        "description": (
            "Hand knitted luxury lounge socks — made for lounging by the fireplace "
            "with a cup of tea, a favourite book, or a glass of wine. "
            "Knitted from a beautiful self-striping yarn without a single seam, "
            "in a beautiful and intricate pattern. Handmade with love and care."
            "\n\n"
            "Quality & Materials\n"
            "80% Wool, 20% Mohair. Self-striping Berry Patch colourway. "
            "About 8.5\" heel to toe (size 7–9). Hand wash cool, hang to dry."
        ),
        "_images": [
            img(S["socks_mohair"], "s-l1600.webp"),
            img(S["socks_mohair"], "s-l500(1).webp"),
            img(S["socks_mohair"], "s-l500(2).webp"),
            img(S["socks_mohair"], "s-l500(3).webp"),
        ],
    },
    {
        "id": "prod_070",
        "name": "Hand Knitted Wool Cat Toy — Rattling Bird",
        "category": "toys",
        "price": 14.99,
        "emoji": "🐦",
        "in_stock": True,
        "sizes": ["One Size"],
        "colors": [],
        "color_images": {},
        "details": {
            "Material": "100% Natural Wool",
            "Size":     "About 4\" including tail",
            "Filling":  "Soft polyester stuffing with tiny rattle",
        },
        "description": (
            "Hand knitted eco-friendly wool cat toy — small, soft, and cute rattling bird. "
            "Perfect for your pet to chew, carry, and swat with no small parts.\n"
            "All parts are hand knitted and embroidered from natural 100% wool, "
            "with a tiny rattle and soft polyester stuffing inside."
            "\n\n"
            "Note\n"
            "The toy shown in photos belongs to our little kitten — "
            "your toy will be brand new and unused."
        ),
        "_images": [
            img(S["toy_bird"], "s-l1600.webp"),
            img(S["toy_bird"], "s-l500(1).webp"),
            img(S["toy_bird"], "s-l500(2).webp"),
            img(S["toy_bird"], "s-l500(3).webp"),
        ],
    },
    {
        "id": "prod_071",
        "name": "Hand Knitted Wool Cat Toy — Rattling Mouse",
        "category": "toys",
        "price": 15.99,
        "emoji": "🐭",
        "in_stock": True,
        "sizes": ["One Size"],
        "colors": [],
        "color_images": {},
        "details": {
            "Material": "100% Natural Wool",
            "Size":     "About 6\" including tail",
            "Filling":  "Soft polyester stuffing with tiny rattle",
        },
        "description": (
            "Hand knitted eco-friendly wool cat toy — small, soft, and cute rattling mouse. "
            "Perfect for your pet to carry, chew, and bat with no small parts.\n"
            "All parts are hand knitted and embroidered from natural 100% wool, "
            "with a tiny rattle and soft polyester stuffing inside.\n"
            "Customer feedback: \"both cats adore it\" — and the toy is very sturdy."
            "\n\n"
            "Note\n"
            "The toy shown in photos belongs to our little kitten — "
            "your toy will be brand new and unused."
        ),
        "_images": [
            img(S["toy_mouse"], "s-l1600.webp"),
            img(S["toy_mouse"], "s-l500(1).webp"),
            img(S["toy_mouse"], "s-l500(2).webp"),
            img(S["toy_mouse"], "s-l500(3).webp"),
        ],
    },
    {
        "id": "prod_072",
        "name": "Hand Knitted Wool Cat Ears Winter Beanie — Bright Pink",
        "category": "hats",
        "price": 30.00,
        "emoji": "🐱",
        "in_stock": True,
        "sizes": ["One Size"],
        "colors": [],
        "color_images": {},
        "details": {
            "Material": "100% Pure Soft Wool",
            "Color":    "Bright Pink",
            "Care":     "Hand wash cool, dry flat",
            "Fit":      "About 20\" circumference",
        },
        "description": (
            "Hand knitted 100% pure soft wool cat ears winter beanie — "
            "soft, warm, breathable, fun, and cozy. "
            "Crafted without a single seam in a beautiful and intricate cable pattern. "
            "One size, about 20\" circumference."
            "\n\n"
            "Care\n"
            "Hand wash in cool water, dry flat."
        ),
        "_images": [
            img(S["beanie_catears"], "s-l1600.webp"),
            img(S["beanie_catears"], "s-l500(1).webp"),
            img(S["beanie_catears"], "s-l500(2).webp"),
            img(S["beanie_catears"], "s-l500(3).webp"),
        ],
    },
]


# ── run ───────────────────────────────────────────────────────────────────────

print(f"\nSeeding {len(PRODUCTS)} products into {TABLE} …\n")

for p in PRODUCTS:
    pid = p["id"]
    print(f"── {pid}  {p['name'][:55]}")

    # 1. upload images
    image_paths = upload_images(pid, p.pop("_images"))

    # 2. build final record
    record = {**p, "images": image_paths}

    # 3. write to DynamoDB
    seed(record)

print(f"\nDone — {len(PRODUCTS)} products added.\n")
