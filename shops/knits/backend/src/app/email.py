"""SES email helpers for the Knits shop."""
import boto3
from app.config import settings

_ses = boto3.client("ses", region_name=settings.aws_region)

FROM_ADDRESS = f"Whimsy Crafts Orders <orders@whimsy-crafts.com>"


def send_order_notification(order: dict) -> None:
    """Send a new-order notification to the shop owner."""
    order_id = order.get("order_id", "—")
    customer = order.get("customer_email") or "—"
    total    = order.get("total", 0)
    items    = order.get("items", [])
    shipping = order.get("shipping_address", {})

    items_html = "".join(
        f"<tr>"
        f"<td style='padding:4px 8px'>{i.get('emoji','')} {i.get('name','')}</td>"
        f"<td style='padding:4px 8px'>{i.get('size','')} / {i.get('color','')}</td>"
        f"<td style='padding:4px 8px'>×{i.get('quantity',1)}</td>"
        f"<td style='padding:4px 8px'>${i.get('price',0)}</td>"
        f"</tr>"
        for i in items
    )

    addr_line = ", ".join(filter(None, [
        shipping.get("line1"), shipping.get("line2"),
        shipping.get("city"), shipping.get("state"),
        shipping.get("zip"), shipping.get("country"),
    ]))

    html = f"""
    <html><body style="font-family:sans-serif;color:#333;max-width:600px">
    <h2>🧶 New order received!</h2>
    <p><strong>Order ID:</strong> {order_id}<br>
       <strong>Customer:</strong> {customer}<br>
       <strong>Ship to:</strong> {order.get('shipping_name','')} — {addr_line}</p>
    <table style="border-collapse:collapse;width:100%">
      <thead><tr style="background:#f5f0eb">
        <th style="padding:6px 8px;text-align:left">Item</th>
        <th style="padding:6px 8px;text-align:left">Options</th>
        <th style="padding:6px 8px;text-align:left">Qty</th>
        <th style="padding:6px 8px;text-align:left">Price</th>
      </tr></thead>
      <tbody>{items_html}</tbody>
    </table>
    <p style="margin-top:16px"><strong>Total charged: ${total}</strong></p>
    <p style="color:#888;font-size:12px">Whimsy Crafts · knits.whimsy-crafts.com</p>
    </body></html>
    """

    try:
        _ses.send_email(
            Source=FROM_ADDRESS,
            Destination={"ToAddresses": [settings.shop_email]},
            Message={
                "Subject": {"Data": f"New order #{order_id[:8]} — ${total}"},
                "Body": {"Html": {"Data": html}},
            },
        )
    except Exception as e:
        # Don't fail the webhook if email sending fails
        print(f"[email] Failed to send order notification: {e}")
