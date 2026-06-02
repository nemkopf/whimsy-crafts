import boto3
import sys
from decimal import Decimal

sys.path.insert(0, "src")

from app.config import settings

dynamodb = boto3.resource("dynamodb", region_name=settings.aws_region)
table = dynamodb.Table(settings.products_table)

products = [
    {
        "id": "prod_001",
        "name": "100% Pure Soft Wool Men's Boot Socks",
        "category": "socks",
        "price": Decimal("25.00"),
        "emoji": "🧦",
        "description": (
            "New custom hand-knit 100% Pure Soft Wool Men's Boot Socks. "
            "Size 9–11 (approximately 10.5\"–11\" long from toes to heel). "
            "Comfortable seamless construction with reinforced heel. "
            "Pick the color: Oatmeal Marled or Brown. "
            "Soft, warm, breathable in pure wool. "
            "Please allow 1–2 weeks to complete your order. "
            "Care: Hand wash cold, dry flat."
        ),
        "details": {
            "Material": "Wool",
            "Size": "9–11",
            "Sock Length": "Mid Calf",
            "Style": "Boot Socks",
            "Features": "Breathable, Moisture Wicking, Seamless, Reinforced heel",
            "Garment Care": "Hand Wash Only",
            "Department": "Men",
            "Handmade": "Yes",
            "Country of Origin": "United States",
        },
        "sizes": ["9–11"],
        "colors": ["Oatmeal Marled", "Brown"],
        "in_stock": True,
        "images": [
            "/images/products/prod_001.webp",
            "/images/products/prod_001_2.webp",
            "/images/products/prod_001_3.webp",
            "/images/products/prod_001_4.webp",
        ],
    },
    {
        "id": "prod_002",
        "name": "Hand-Knitted Kawaii Bunny Toy",
        "category": "toys",
        "price": Decimal("49.99"),
        "emoji": "🐰",
        "description": (
            "Hand-knitted little white rabbit — a one-of-a-kind handmade piece "
            "crafted with attention to detail and a love for simple, timeless design. "
            "The bunny comes fully dressed in a handcrafted outfit: "
            "knitted dress with button closure at the back, removable hood, "
            "knitted removable shorts, and a mini shoulder bag with embroidered flower detail. "
            "Hand-knitted with soft yarn, stuffed with soft filling, face is fully embroidered. "
            "Approx. 9 inches tall."
        ),
        "details": {
            "Type": "Stuffed toy",
            "Animal": "Rabbit",
            "Size": "Small (6–14 in)",
            "Color": "White/Pink/Yellow",
            "Features": "Handmade, Hand-knitted",
            "Country of Origin": "United States",
        },
        "sizes": ["One Size"],
        "colors": ["White"],
        "in_stock": True,
        "images": [
            "/images/products/prod_002.webp",
            "/images/products/prod_002_2.webp",
            "/images/products/prod_002_4.webp",   # _3 is a different design, skipped
        ],
    },
    {
        "id": "prod_003",
        "name": "Hand-Knitted Wool Ear Warmer with Cat Charm",
        "category": "hats",
        "price": Decimal("25.00"),
        "emoji": "🐱",
        "description": (
            "Hand knitted 100% Pure Soft Wool Women's Ear Warmer Headband "
            "embellished with a Cat Charm. "
            "One Size (fits a head of about 22\" in circumference). "
            "Color: Black/Bronze. "
            "Soft, warm, chunky, cute, cozy, seamless, breathable. "
            "Care: Hand wash cool, flat dry."
        ),
        "details": {
            "Material": "100% Merino Wool",
            "Pattern": "Geometric",
            "Size": "One Size",
            "Accents": "Cat charm",
            "Style": "Headband",
            "Features": "Breathable, Limited Edition, Stretch",
            "Fabric Type": "Knit",
            "Department": "Women",
            "Handmade": "Yes",
            "Country of Origin": "United States",
        },
        "sizes": ["One Size"],
        "colors": ["Black / Bronze"],
        "in_stock": True,
        "images": [
            "/images/products/prod_003.webp",
            "/images/products/prod_003_2.webp",
            "/images/products/prod_003_3.webp",
            "/images/products/prod_003_4.webp",
            "/images/products/prod_003_5.webp",
            "/images/products/prod_003_6.webp",
        ],
    },
    {
        "id": "prod_004",
        "name": "Angora Wool Fingerless Gloves with Pearl Beads",
        "category": "gloves",
        "price": Decimal("36.00"),
        "emoji": "🧤",
        "description": (
            "Hand knitted soft Angora/Merino Wool Blend Women's Fingerless Gloves/Hand Warmers. "
            "One Size (about 8.5\" long). Color: Ivory. "
            "Soft, fuzzy, and snuggly — hand-knitted without a single seam "
            "in a beautiful intricate lace pattern, embellished with pearl beads. "
            "Care: Hand wash in cool water, hang to dry."
        ),
        "details": {
            "Material": "Angora, Wool",
            "Size": "One Size",
            "Style": "Glove",
            "Glove Length": "Wrist",
            "Features": "Fingerless",
            "Accents": "Beaded",
            "Fabric Type": "Knit",
            "Department": "Women",
        },
        "sizes": ["One Size"],
        "colors": ["Ivory"],
        "in_stock": True,
        "images": [
            "/images/products/prod_004.webp",
            "/images/products/prod_004_2.webp",
            "/images/products/prod_004_3.webp",
            "/images/products/prod_004_4.webp",
        ],
    },
    {
        "id": "prod_005",
        "name": "Hand-Knitted Wool Doll Shoes / Booties",
        "category": "toys",
        "price": Decimal("10.00"),
        "emoji": "🩰",
        "description": (
            "Hand knit soft, cute, stretchy pull-on booties for 1/3 or 1/4 BJD. "
            "100% wool is stretchy and makes the booties very forgiving in sizing. "
            "Choose from Powder Blue, Brown, Red, or Cream White "
            "(custom colors are also possible — just ask!). "
            "Size: approx. 2.75\" long × 1.25\" wide."
        ),
        "details": {
            "Material": "Wool",
            "Doll Type": "Dollfie & BJD",
            "Compatible Doll Size": "SD / MSD",
            "Item Length": "2.75 in",
            "Clothing Type": "Shoes",
            "Handmade": "Yes",
            "Country of Origin": "United States",
        },
        "sizes": ["SD / MSD BJD"],
        "colors": ["Powder Blue", "Brown", "Red", "Cream White"],
        "in_stock": True,
        "images": [
            "/images/products/prod_005.webp",
            "/images/products/prod_005_2.webp",
            "/images/products/prod_005_3.webp",
            "/images/products/prod_005_4.webp",
            "/images/products/prod_005_5.webp",
            "/images/products/prod_005_6.webp",
            "/images/products/prod_005_7.webp",
        ],
    },
    {
        "id": "prod_006",
        "name": "Fine Washable Wool Women's Socks",
        "category": "socks",
        "price": Decimal("22.00"),
        "emoji": "🧦",
        "description": (
            "Hand knit Soft Fine Washable Wool Women's Socks. "
            "Size 7–9 (about 9\" long). Color: Blue Multi Striped. "
            "Made from versatile and lightweight wool blend yarn (75% Wool, 25% Nylon). "
            "Features: seamless construction, round toe, reinforced heel, machine washable. "
            "Care: Machine wash in cool water, hang to dry."
        ),
        "details": {
            "Material": "Wool (75% Wool, 25% Nylon)",
            "Pattern": "Striped",
            "Size": "7–9",
            "Sock Length": "Mid Calf",
            "Style": "Crew Socks",
            "Features": "Breathable, Lightweight, Moisture Wicking, Seamless, Reinforced heel",
            "Garment Care": "Machine Washable",
            "Department": "Women",
            "Handmade": "Yes",
            "Country of Origin": "United States",
        },
        "sizes": ["7–9"],
        "colors": ["Blue Multi"],
        "in_stock": True,
        "images": [
            "/images/products/prod_006.webp",
            "/images/products/prod_006_2.webp",
            "/images/products/prod_006_3.webp",
            "/images/products/prod_006_4.webp",
        ],
    },
    {
        "id": "prod_007",
        "name": "Hand-Knitted Fire Red Horse Amigurumi",
        "category": "toys",
        "price": Decimal("40.00"),
        "emoji": "🐴",
        "description": (
            "Hand knit symbol of 2026 — the Fire Red Horse. "
            "Toy/Amigurumi in soft wool, stuffed and soft, with bead eyes. "
            "Approx. 7\" × 7\". "
            "The Fire Horse is the Chinese Zodiac symbol for 2026, "
            "associated with passion, resilience, strength, freedom, and endurance. "
            "A unique collectible or gift. "
            "Note: not intended for young children or pets."
        ),
        "details": {
            "Animal": "Horse",
            "Size": "Small (6–14 in)",
            "Color": "Red",
            "Handmade": "Yes",
        },
        "sizes": ["One Size"],
        "colors": ["Red"],
        "in_stock": True,
        "images": [
            "/images/products/prod_007.webp",
            "/images/products/prod_007_2.webp",
            "/images/products/prod_007_3.webp",
            "/images/products/prod_007_4.webp",
        ],
    },
    {
        "id": "prod_008",
        "name": "100% Pure Soft Wool Men's Socks — Brown or Gray",
        "category": "socks",
        "price": Decimal("25.00"),
        "emoji": "🧦",
        "description": (
            "Hand knitted 100% Pure Soft Wool Men's Socks. "
            "Size 9–11 (about 10.5\"–11\" long from toes to heel). "
            "Comfortable seamless construction with reinforced heel. "
            "Pick the color: Brown or Gray. "
            "Soft, warm, breathable in pure wool. "
            "Care: Hand wash cold, dry flat."
        ),
        "details": {
            "Material": "100% Merino Wool",
            "Pattern": "Striped",
            "Size": "9–11",
            "Sock Length": "Mid Calf",
            "Style": "Crew Socks",
            "Features": "Seamless, Reinforced heel, Breathable, Moisture Wicking",
            "Garment Care": "Hand Wash Only",
            "Department": "Men",
            "Handmade": "Yes",
            "Country of Origin": "United States",
        },
        "sizes": ["9–11"],
        "colors": ["Brown", "Gray"],
        "in_stock": True,
        "images": [
            "/images/products/prod_008.webp",
            "/images/products/prod_008_2.webp",
            "/images/products/prod_008_3.webp",
            "/images/products/prod_008_4.webp",
        ],
    },
    {
        "id": "prod_009",
        "name": "100% Pure Soft Wool Men's Socks — Green or Oatmeal",
        "category": "socks",
        "price": Decimal("25.00"),
        "emoji": "🧦",
        "description": (
            "Hand-knit 100% Pure Soft Wool Men's Socks. "
            "Size 9–11 (about 10.5\"–11\" long from toes to heel). "
            "Comfortable seamless construction. "
            "Pick the color: Forest Green or Oatmeal. "
            "Soft, warm, breathable in pure wool. "
            "Please allow 1–2 weeks to complete your order. "
            "Care: Hand wash cold, dry flat."
        ),
        "details": {
            "Material": "100% Merino Wool",
            "Pattern": "Solid",
            "Size": "9–11",
            "Sock Length": "Mid Calf",
            "Style": "Crew Socks",
            "Features": "Seamless, Reinforced heel, Breathable, Moisture Wicking",
            "Garment Care": "Hand Wash Only",
            "Department": "Men",
            "Handmade": "Yes",
            "Country of Origin": "United States",
        },
        "sizes": ["9–11"],
        "colors": ["Forest Green", "Oatmeal"],
        "in_stock": True,
        "images": [
            "/images/products/prod_009.webp",
            "/images/products/prod_009_2.webp",
            "/images/products/prod_009_3.webp",
            "/images/products/prod_009_4.webp",
            "/images/products/prod_009_5.webp",  # _6+ are competitor ads
        ],
    },
    {
        "id": "prod_010",
        "name": "Hand-Knitted Wool Blend Winter Beanie Hat",
        "category": "hats",
        "price": Decimal("30.00"),
        "emoji": "🧢",
        "description": (
            "Hand knitted, soft, warm, fun, and uniquely designed Winter Beanie Hat "
            "with 3 pom-poms. One Size. "
            "Material: Wool Blend. Color: Red/Black. "
            "Care: Hand wash in cool water, dry flat."
        ),
        "details": {
            "Material": "Wool Blend",
            "Size": "One Size",
            "Style": "Beanie",
            "Features": "Breathable, Limited Edition, Stretch",
            "Fabric Type": "Knit",
            "Department": "Women",
            "Garment Care": "Hand Wash Only",
            "Country of Origin": "United States",
        },
        "sizes": ["One Size"],
        "colors": ["Red / Black"],
        "in_stock": True,
        "images": [
            "/images/products/prod_010.webp",
            "/images/products/prod_010_2.webp",
            "/images/products/prod_010_3.webp",
            "/images/products/prod_010_4.webp",
        ],
    },
]

for product in products:
    table.put_item(Item=product)
    print(f"OK: {product['name']}")

print(f"\nSeeded {len(products)} products into {settings.products_table}")
