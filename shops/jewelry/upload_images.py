#!/usr/bin/env python3
"""
Upload product images from local eBay _files folders to the jewelry S3 bucket.

Each product maps to one eBay listing folder; the relevant image files
(s-l1600.webp, s-l500.webp, s-l500(1-3).webp) are uploaded to
  s3://jewelry.whimsy-crafts.com/images/products/<product_id>/

Usage:
    AWS_PROFILE=default python upload_images.py [--dry-run]
"""
import os
import sys
import boto3
from pathlib import Path

BUCKET   = "jewelry.whimsy-crafts.com"
REGION   = "us-east-1"
EBAY_DIR = Path(__file__).parent / "ebay"

DRY_RUN = "--dry-run" in sys.argv

# Map product IDs to the relevant _files folder (partial folder name match is fine)
PRODUCT_FOLDERS = {
    "jew_001": "Handmade Strawberry Quartz Chrysoprase Bracelet Gemstone Jewelry Adjustable 7_ _ eBay_files",
    "jew_002": "OOAK Strawberry Quartz Bracelet Handmade Pink Gemstone Adjustable 6.5-7.25_ _ eBay_files",
    "jew_003": "Handmade Natural Amethyst Artisan Bracelet Purple Gemstone Adjustable 7-7.5_ _ eBay_files",
    "jew_004": "New Artisan Handmade Miyuki Seed Bead Blue Flower Bracelet Adjustable 7-7.5_ _ eBay_files",
    "jew_005": "NEW Handmade Purple Amethyst Cluster Earrings 925 Sterling Silver CZ Leverbacks _ eBay_files",
    "jew_006": "OOAK Artisan Cat Earrings Chrysoprase 925 Sterling Silver CZ Leverbacks Handmade _ eBay_files",
    "jew_007": "Handmade Freshwater Pearls Cluster Earrings 925 Sterling Silver CZ Leverbacks _ eBay_files",
    "jew_008": "New Handmade Artisan Fish Charm Stretch Bracelet Blue Aventurine Quartz Beads 7_ _ eBay_files",
    "jew_009": "New Handmade Miyuki Seed Bead Daisy Floral Woven Bracelet Adjustable 7_–7.5_ _ eBay_files",
}

# These filenames are exactly what seed_products.py references
FILENAMES = [
    "s-l1600.webp",
    "s-l500.webp",
    "s-l500(1).webp",
    "s-l500(2).webp",
    "s-l500(3).webp",
    "s-l500(4).webp",
]

CONTENT_TYPES = {
    ".webp": "image/webp",
    ".jpg":  "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png":  "image/png",
}


def upload():
    s3 = boto3.client("s3", region_name=REGION)
    total_ok = 0
    total_miss = 0

    for product_id, folder_name in PRODUCT_FOLDERS.items():
        src_dir = EBAY_DIR / folder_name
        if not src_dir.exists():
            print(f"  ✗ {product_id}: folder not found: {src_dir}")
            continue

        for fname in FILENAMES:
            src = src_dir / fname
            if not src.exists():
                print(f"  - {product_id}/{fname}: not found (skipping)")
                total_miss += 1
                continue

            s3_key = f"images/products/{product_id}/{fname}"
            ext = Path(fname).suffix.lower()
            content_type = CONTENT_TYPES.get(ext, "application/octet-stream")

            if DRY_RUN:
                print(f"  [dry-run] would upload {src.name} -> s3://{BUCKET}/{s3_key}")
            else:
                s3.upload_file(
                    str(src),
                    BUCKET,
                    s3_key,
                    ExtraArgs={
                        "ContentType": content_type,
                        "CacheControl": "public, max-age=31536000, immutable",
                    },
                )
                print(f"  OK s3://{BUCKET}/{s3_key}")

            total_ok += 1

    print(f"\n{'[dry-run] ' if DRY_RUN else ''}Done — {total_ok} uploaded, {total_miss} missing")


if __name__ == "__main__":
    upload()
