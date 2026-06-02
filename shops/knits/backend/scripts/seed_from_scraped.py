"""
Seed DynamoDB from scraped_products.json.
Clears all existing items first, then writes all 43 scraped products.
"""
import boto3, json, sys
from decimal import Decimal

sys.path.insert(0, "src")
from app.config import settings

dynamodb = boto3.resource("dynamodb", region_name=settings.aws_region)
table    = dynamodb.Table(settings.products_table)

# ── load scraped data ─────────────────────────────────────────────────────────
with open("scripts/scraped_products.json", encoding="utf-8") as f:
    products = json.load(f)

# ── clear existing items ──────────────────────────────────────────────────────
print("Scanning for existing items...")
existing = table.scan(ProjectionExpression="id")["Items"]
print(f"Deleting {len(existing)} existing items...")
with table.batch_writer() as batch:
    for item in existing:
        batch.delete_item(Key={"id": item["id"]})

# ── seed new items ────────────────────────────────────────────────────────────
print(f"\nSeeding {len(products)} products...")
for p in products:
    item = {
        "id":          p["id"],
        "name":        p["name"],
        "category":    p.get("category", ""),
        "price":       Decimal(str(p["price"])) if p.get("price") else Decimal("0"),
        "emoji":       p.get("emoji", ""),
        "description": p.get("description", ""),
        "details":     p.get("details", {}),
        "sizes":       p.get("sizes", ["One Size"]),
        "colors":      p.get("colors", []),
        "in_stock":    p.get("in_stock", True),
        "images":      p.get("images", []),
        "color_images": p.get("color_images", {}),
    }
    table.put_item(Item=item)
    imgs = len(item["images"])
    print(f"  OK  {item['id']}  [{item['category']}]  {imgs} imgs  {item['name'][:55]}")

print(f"\nDone — {len(products)} products in {settings.products_table}")
