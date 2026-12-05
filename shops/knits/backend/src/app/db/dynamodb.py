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
    """Full replace of a product. Preserves status field. Returns the saved dict with float price."""
    from decimal import Decimal
    existing = get_product(product_id)
    item = {**data, "id": product_id}
    if existing and "status" in existing:
        item["status"] = existing["status"]
    if "price" in item:
        item["price"] = Decimal(str(item["price"]))
    products_table.put_item(Item=item)
    return {**data, "id": product_id}   # return original types for JSON


def next_product_id(prefix: str) -> str:
    """Next id after the highest existing <prefix>NNN, e.g. prod_072 -> prod_073."""
    nums = []
    kwargs = {"ProjectionExpression": "id"}
    while True:
        response = products_table.scan(**kwargs)
        for item in response.get("Items", []):
            suffix = item["id"][len(prefix):]
            if item["id"].startswith(prefix) and suffix.isdigit():
                nums.append(int(suffix))
        if "LastEvaluatedKey" not in response:
            break
        kwargs["ExclusiveStartKey"] = response["LastEvaluatedKey"]
    return f"{prefix}{max(nums, default=0) + 1:03d}"


def create_product(item: dict) -> dict:
    """Insert a new product; fails if the id already exists."""
    from decimal import Decimal
    products_table.put_item(
        Item={**item, "price": Decimal(str(item.get("price", 0)))},
        ConditionExpression="attribute_not_exists(id)",
    )
    return item


def update_product_status(product_id: str, status: str):
    products_table.update_item(
        Key={"id": product_id},
        UpdateExpression="SET #s = :v",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={":v": status},
    )


def list_products(category: str = None, for_sale_only: bool = True):
    filter_expr = Attr("status").eq("for sale") if for_sale_only else None
    if category:
        cat_expr = Attr("category").eq(category)
        filter_expr = (filter_expr & cat_expr) if filter_expr else cat_expr
    kwargs = {"FilterExpression": filter_expr} if filter_expr else {}
    response = products_table.scan(**kwargs)
    return response.get("Items", [])


# ── Orders ────────────────────────────────────────────


def get_order(order_id: str):
    response = orders_table.get_item(Key={"order_id": order_id})
    return response.get("Item")


def _floats_to_decimal(obj):
    """Recursively convert float values to Decimal for DynamoDB."""
    from decimal import Decimal
    if isinstance(obj, float):
        return Decimal(str(obj))
    if isinstance(obj, dict):
        return {k: _floats_to_decimal(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_floats_to_decimal(v) for v in obj]
    return obj


def create_order(order: dict):
    orders_table.put_item(Item=_floats_to_decimal(order))
    return order


def update_order(order_id: str, fields: dict):
    """Merge `fields` into an existing order record."""
    from decimal import Decimal

    set_parts, names, values = [], {}, {}
    for i, (k, v) in enumerate(fields.items()):
        nk, vk = f"#f{i}", f":v{i}"
        set_parts.append(f"{nk} = {vk}")
        names[nk] = k
        values[vk] = Decimal(str(v)) if isinstance(v, float) else v

    orders_table.update_item(
        Key={"order_id": order_id},
        UpdateExpression="SET " + ", ".join(set_parts),
        ExpressionAttributeNames=names,
        ExpressionAttributeValues=values,
    )


def update_order_status(order_id: str, status: str):
    update_order(order_id, {"status": status})
