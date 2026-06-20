#!/usr/bin/env python3
"""
Seed the jewelry-products DynamoDB table with the 7 products scraped from eBay.
Run after `terraform apply` has created the table.

Usage:
    AWS_PROFILE=default python seed_products.py
"""
import boto3
from decimal import Decimal

TABLE_NAME = "jewelry-products"
REGION     = "us-east-1"
BUCKET     = "jewelry.whimsy-crafts.com"

def img(product_id, *filenames):
    """Return CloudFront-relative image paths."""
    return [f"/images/products/{product_id}/{f}" for f in filenames]

PRODUCTS = [
    {
        "id": "jew_001",
        "name": "Strawberry Quartz & Chrysoprase Bracelet",
        "category": "bracelet",
        "price": Decimal("35.00"),
        "emoji": "💎",
        "description": (
            "Handmade gemstone bracelet featuring genuine strawberry quartz, chrysoprase, and jasper beads "
            "in soft pink, green, and creamy white tones.\n\n"
            "Materials\n"
            "• Genuine strawberry quartz (pink beads & cluster)\n"
            "• Genuine chrysoprase (green oval beads)\n"
            "• Jasper accent beads (white & pale green)\n"
            "• Tiny Japanese gold-color accent beads\n"
            "• Gold-tone nickel-free metal components\n"
            "• Professional jeweler's wire construction\n\n"
            "Size\n"
            "Adjustable fit approximately 6.5\"–7\"\n\n"
            "Stone Meanings\n"
            "• Strawberry Quartz — associated with love, warmth, emotional balance, and positive energy\n"
            "• Chrysoprase — believed to encourage optimism, confidence, and inner harmony\n"
            "• Jasper — known as a nurturing stone connected with grounding and calmness\n\n"
            "Each bracelet is handmade and one of a kind, with natural variations in the gemstones that "
            "make every piece unique. Ships in a jewelry box."
        ),
        "sizes": ["One Size"],
        "colors": [],
        "in_stock": True,
        "images": img("jew_001", "s-l1600.webp", "s-l500.webp", "s-l500(1).webp", "s-l500(2).webp", "s-l500(3).webp"),
        "details": {
            "Main Stone": "Strawberry Quartz",
            "Secondary Stone": "Chrysoprase",
            "Material": "Gemstone, Stone",
            "Wrist Size": "Adjustable 6.5\"–7\"",
            "Handmade": "Yes",
        },
        "color_images": {},
    },
    {
        "id": "jew_002",
        "name": "Strawberry Quartz Pink Bracelet",
        "category": "bracelet",
        "price": Decimal("28.00"),
        "emoji": "🌸",
        "description": (
            "Handmade strawberry quartz bracelet featuring a mix of genuine round and free-form gemstone beads "
            "in soft rosy pink tones, accented with shimmering glass beads and ornate silver-tone findings. "
            "The combination of smooth rounds, organic shapes, and metallic details creates a romantic, "
            "artisan-style design with a slightly vintage feel.\n\n"
            "Materials\n"
            "• Genuine strawberry quartz round & free-form beads\n"
            "• Accent glass beads in coordinating pink tones\n"
            "• Silver-tone findings and spacer caps\n"
            "• Professional jeweler's wire construction\n\n"
            "Size\n"
            "Adjustable from approximately 6.5\"–7.25\"\n\n"
            "Stone Meaning\n"
            "Strawberry quartz is associated with love, emotional warmth, positivity, and gentle calming energy.\n\n"
            "Each bracelet is individually handmade — natural variations in the gemstones make every piece unique. "
            "Ships in a jewelry box."
        ),
        "sizes": ["One Size"],
        "colors": [],
        "in_stock": True,
        "images": img("jew_002", "s-l1600.webp", "s-l500.webp", "s-l500(1).webp", "s-l500(2).webp", "s-l500(3).webp"),
        "details": {
            "Main Stone": "Strawberry Quartz",
            "Material": "Gemstone, Stone",
            "Wrist Size": "Adjustable 6.5\"–7.25\"",
            "Handmade": "Yes",
        },
        "color_images": {},
    },
    {
        "id": "jew_003",
        "name": "Natural Amethyst Bracelet",
        "category": "bracelet",
        "price": Decimal("30.00"),
        "emoji": "💜",
        "description": (
            "Handmade amethyst bracelet featuring a beautiful mix of genuine gemstone beads in varying shapes, "
            "sizes, and shades of purple. Faceted rounds, smooth round beads, and organic free-form stones "
            "come together in an elegant, asymmetrical design that highlights the natural beauty and unique "
            "character of amethyst.\n\n"
            "Materials\n"
            "• Genuine amethyst beads\n"
            "• Faceted, round, and free-form gemstone beads\n"
            "• Purple and gold glass accent beads\n"
            "• Gold-tone findings\n"
            "• Professional jeweler's wire construction\n\n"
            "Size\n"
            "Adjustable from approximately 7\"–7.5\"\n\n"
            "Stone Meaning\n"
            "Amethyst is traditionally associated with calmness, balance, intuition, and inner peace. "
            "It has long been valued as a stone of wisdom and spiritual protection.\n\n"
            "Ships in a jewelry box."
        ),
        "sizes": ["One Size"],
        "colors": [],
        "in_stock": True,
        "images": img("jew_003", "s-l1600.webp", "s-l500.webp", "s-l500(1).webp", "s-l500(2).webp", "s-l500(3).webp"),
        "details": {
            "Main Stone": "Amethyst",
            "Material": "Gemstone, Glass",
            "Wrist Size": "Adjustable 7\"–7.5\"",
            "Handmade": "Yes",
        },
        "color_images": {},
    },
    {
        "id": "jew_004",
        "name": "Blue Flower Miyuki Bracelet",
        "category": "bracelet",
        "price": Decimal("25.00"),
        "emoji": "🌸",
        "description": (
            "Handmade bracelet woven from premium Japanese Miyuki seed beads in a delicate floral pattern "
            "inspired by tiny forget-me-not flowers.\n\n"
            "Materials\n"
            "• Genuine Japanese Miyuki seed beads\n"
            "• Silver-tone lobster clasp\n"
            "• Adjustable extender chain\n"
            "• Strong beading thread construction\n\n"
            "Size\n"
            "Adjustable from approximately 7\"–7.5\"\n\n"
            "Features\n"
            "• Handmade and one of a kind\n"
            "• Intricate floral vine design\n"
            "• Lightweight and comfortable to wear\n"
            "• Secure silver-tone lobster clasp\n"
            "• Adjustable fit for added versatility\n\n"
            "Perfect for spring and summer outfits, cottagecore style, nature lovers, or anyone "
            "who appreciates delicate handcrafted beadwork."
        ),
        "sizes": ["One Size"],
        "colors": [],
        "in_stock": True,
        "images": img("jew_004", "s-l1600.webp", "s-l500.webp", "s-l500(1).webp", "s-l500(2).webp", "s-l500(3).webp"),
        "details": {
            "Style": "Beaded",
            "Theme": "Flowers & Plants",
            "Material": "Japanese Miyuki Glass Beads",
            "Wrist Size": "Adjustable 7\"–7.5\"",
            "Country of Origin": "United States",
        },
        "color_images": {},
    },
    {
        "id": "jew_005",
        "name": "Amethyst Cluster Earrings",
        "category": "earrings",
        "price": Decimal("55.00"),
        "emoji": "✨",
        "description": (
            "Handmade amethyst cluster earrings featuring natural amethyst gemstone chips in soft lavender "
            "and deep purple tones, creating an elegant organic look with beautiful movement and shimmer. "
            "Their shape resembles lilac blossoms or tiny grape clusters.\n\n"
            "Details\n"
            "• Genuine natural amethyst gemstones\n"
            "• 925 sterling silver CZ leverback hooks\n"
            "• All other hardware is stainless steel and nickel-free\n"
            "• Handmade artisan design, one of a kind\n"
            "• Approx. 2\" long including hooks\n"
            "• Lightweight and comfortable for everyday wear or special occasions\n\n"
            "Stone Meaning\n"
            "Amethyst is traditionally associated with calmness, balance, intuition, and inner peace, "
            "and has long been cherished as a protective and spiritual stone.\n\n"
            "Ships in a jewelry box."
        ),
        "sizes": ["One Size"],
        "colors": [],
        "in_stock": True,
        "images": img("jew_005", "s-l1600.webp", "s-l500.webp", "s-l500(1).webp", "s-l500(2).webp", "s-l500(3).webp"),
        "details": {
            "Main Stone": "Amethyst",
            "Metal": "925 Sterling Silver",
            "Closure": "Leverback",
            "Length": "Approx. 2\"",
            "Ear Area": "Lobe",
        },
        "color_images": {},
    },
    {
        "id": "jew_006",
        "name": "Cat & Chrysoprase Earrings",
        "category": "earrings",
        "price": Decimal("49.00"),
        "emoji": "🐱",
        "description": (
            "One-of-a-kind handmade cat earrings full of character. They feature 925 sterling silver CZ "
            "leverback hooks, a whimsical stainless steel cat charm, a soft green semiprecious chrysoprase "
            "chalcedony bead, and a sparkling yellow glass accent bead. Perfect for cat lovers and anyone "
            "who appreciates unique handmade jewelry with meaning.\n\n"
            "Details\n"
            "• 925 sterling silver CZ leverback hooks\n"
            "• Stainless steel two-sided cat charm\n"
            "• Green semiprecious chrysoprase chalcedony bead\n"
            "• Yellow glass bead accent\n"
            "• Approx. 2\" long including hooks\n"
            "• Lightweight and comfortable to wear\n\n"
            "Stone Meaning\n"
            "Chrysoprase is often called the 'Stone of Venus' and is associated with emotional healing, "
            "calming the mind, and boosting motivation. Traditionally believed to attract prosperity, "
            "good fortune, and success.\n\n"
            "Ships in a jewelry box."
        ),
        "sizes": ["One Size"],
        "colors": [],
        "in_stock": True,
        "images": img("jew_006", "s-l1600.webp", "s-l500.webp", "s-l500(1).webp", "s-l500(2).webp", "s-l500(3).webp"),
        "details": {
            "Main Stone": "Chrysoprase",
            "Metal": "925 Sterling Silver",
            "Closure": "Leverback",
            "Length": "Approx. 2\"",
            "Ear Area": "Lobe",
        },
        "color_images": {},
    },
    {
        "id": "jew_007",
        "name": "Freshwater Pearl Cluster Earrings",
        "category": "earrings",
        "price": Decimal("55.00"),
        "emoji": "🤍",
        "description": (
            "Handmade freshwater pearl cluster earrings featuring genuine rice-shaped pearls with beautiful "
            "natural luster and soft iridescence. Multiple pearl drops are gathered into elegant cascading "
            "clusters, creating graceful movement and a timeless, romantic look.\n\n"
            "Materials\n"
            "• Genuine freshwater pearls (11 pearls per earring)\n"
            "• 925 Sterling silver leverback hooks\n"
            "• Cubic zirconia accents on leverbacks\n"
            "• Stainless steel pins, rings, and findings\n"
            "• Nickel-free components\n\n"
            "Features\n"
            "• About 2\" long\n"
            "• Handmade and one of a kind\n"
            "• Elegant pearl cluster design\n"
            "• Comfortable and secure leverback closure\n"
            "• Lightweight with beautiful movement\n\n"
            "Freshwater pearls are cherished for their natural beauty and timeless elegance. "
            "Traditionally associated with wisdom, purity, and grace, they have been treasured "
            "in jewelry for centuries.\n\n"
            "Ships in a jewelry box."
        ),
        "sizes": ["One Size"],
        "colors": [],
        "in_stock": True,
        "images": img("jew_007", "s-l1600.webp", "s-l500.webp", "s-l500(1).webp", "s-l500(2).webp", "s-l500(3).webp"),
        "details": {
            "Main Stone": "Freshwater Pearl",
            "Metal": "925 Sterling Silver",
            "Closure": "Leverback",
            "Length": "Approx. 2\"",
            "Ear Area": "Lobe",
        },
        "color_images": {},
    },
    {
        "id": "jew_008",
        "name": "Fish Charm & Blue Aventurine Bracelet",
        "category": "bracelet",
        "price": Decimal("25.00"),
        "emoji": "🐟",
        "description": (
            "Handmade fish bracelet inspired by sunny beach days, clear coastal waters, and the peaceful "
            "beauty of marine life. At the center is a charming ceramic fish focal bead in soft aqua and "
            "white tones, surrounded by genuine blue aventurine and quartz beads in a soothing palette of "
            "seafoam, sky blue, and frosted white. Japanese Miyuki glass beads in clear and sunny yellow "
            "add subtle sparkle and contrast, creating a design that feels fresh, cheerful, and "
            "unmistakably coastal.\n\n"
            "Materials\n"
            "• Ceramic fish focal charm\n"
            "• Genuine blue aventurine beads\n"
            "• Genuine quartz beads\n"
            "• Japanese Miyuki glass accent beads (clear and yellow)\n"
            "• Double elastic beading cord\n\n"
            "Size\n"
            "Stretch fit, approximately 7\"\n\n"
            "Handmade and one of a kind. Ships in a jewelry box."
        ),
        "sizes": ["One Size"],
        "colors": [],
        "in_stock": True,
        "images": img("jew_008", "s-l1600.webp", "s-l500.webp", "s-l500(1).webp", "s-l500(2).webp", "s-l500(3).webp", "s-l500(4).webp"),
        "details": {
            "Main Stone": "Blue Aventurine",
            "Material": "Gemstone, Glass",
            "Color": "Blue/White",
            "Wrist Size": "Stretch fit, approx. 7\"",
            "Handmade": "Yes",
        },
        "color_images": {},
    },
    {
        "id": "jew_009",
        "name": "Daisy Miyuki Bracelet",
        "category": "bracelet",
        "price": Decimal("25.00"),
        "emoji": "🌼",
        "description": (
            "Handmade daisy bracelet carefully crafted from premium Japanese Miyuki seed beads. Delicate "
            "white flowers with sunny yellow centers are woven together to create a timeless design that "
            "is both playful and elegant. Each bracelet is handwoven using strong beading thread for "
            "durability and comfortable everyday wear. The minimalist floral pattern makes it easy to pair "
            "with casual outfits, spring and summer wardrobes, cottagecore styles, or layered bracelet stacks.\n\n"
            "Materials\n"
            "• Premium Japanese Miyuki seed beads\n"
            "• White daisy flower design with yellow centers\n"
            "• Stainless steel lobster clasp and findings\n"
            "• Durable beading thread construction\n\n"
            "Size\n"
            "Adjustable, approximately 7\"–7.5\"\n\n"
            "Handmade and one of a kind. Ships in a jewelry box."
        ),
        "sizes": ["One Size"],
        "colors": [],
        "in_stock": True,
        "images": img("jew_009", "s-l1600.webp", "s-l500.webp", "s-l500(1).webp", "s-l500(2).webp", "s-l500(3).webp"),
        "details": {
            "Material": "Japanese Miyuki Glass Beads",
            "Color": "White/Yellow/Green",
            "Style": "Beaded",
            "Wrist Size": "Adjustable 7\"–7.5\"",
            "Handmade": "Yes",
        },
        "color_images": {},
    },
]


def seed():
    dynamodb = boto3.resource("dynamodb", region_name=REGION)
    table = dynamodb.Table(TABLE_NAME)

    for product in PRODUCTS:
        table.put_item(Item=product)
        print(f"  OK {product['id']} - {product['name']}")

    print(f"\nSeeded {len(PRODUCTS)} products into {TABLE_NAME}")


if __name__ == "__main__":
    seed()
