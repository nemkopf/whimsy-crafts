import boto3
from boto3.dynamodb.conditions import Attr
from app.config import settings

dynamodb = boto3.resource("dynamodb", region_name=settings.aws_region)

products_table = dynamodb.Table(settings.products_table)
orders_table = dynamodb.Table(settings.orders_table)


# ── Products ──────────────────────────────────────────


def get_product(product_id: str):
    response = products_table.get_item(Key={"id": product_id})
    return response.get("Item")


def update_product(product_id: str, data: dict) -> dict:
    """Full replace of a product. Returns the saved dict with float price."""
    from decimal import Decimal
    item = {**data, "id": product_id}
    if "price" in item:
        item["price"] = Decimal(str(item["price"]))
    products_table.put_item(Item=item)
    return {**data, "id": product_id}   # return original types for JSON


def list_products(category: str = None):
    if category:
        response = products_table.scan(FilterExpression=Attr("category").eq(category))
    else:
        response = products_table.scan()
    return response.get("Items", [])


# ── Orders ────────────────────────────────────────────


def get_order(order_id: str):
    response = orders_table.get_item(Key={"order_id": order_id})
    return response.get("Item")


def create_order(order: dict):
    orders_table.put_item(Item=order)
    return order


def update_order_status(order_id: str, status: str):
    orders_table.update_item(
        Key={"order_id": order_id},
        UpdateExpression="SET #s = :status",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={":status": status},
    )
