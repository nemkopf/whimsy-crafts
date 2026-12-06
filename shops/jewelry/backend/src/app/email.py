"""SES email helpers for the Jewelry shop."""
import boto3
from app.config import settings

_ses = boto3.client("ses", region_name=settings.aws_region)

FROM_ADDRESS = "Whimsy Jewels Orders <orders@whimsy-crafts.com>"


def _owner_recipients() -> list[str]:
    """The shop mailbox plus any extra addresses from NOTIFY_EMAILS, without duplicates."""
    extra = [a.strip() for a in settings.notify_emails.split(",") if a.strip()]
    return list(dict.fromkeys([settings.shop_email, *extra]))


def send_order_notification(order: dict, stripe_line_items=None) -> None:
    """Send a new-order notification to the shop owner."""
    order_id = order.get("order_id", "—")
    customer = order.get("customer_email") or "—"
    total    = order.get("total", 0)
    items    = order.get("items", [])
    shipping = order.get("shipping_address", {})

    if items:
        # Full detail from DynamoDB — emoji, size, color
        items_html = "".join(
            f"<tr>"
            f"<td style='padding:4px 8px'>{i.get('emoji','')} {i.get('name','')}</td>"
            f"<td style='padding:4px 8px'>{i.get('size','')} / {i.get('color','')}</td>"
            f"<td style='padding:4px 8px'>×{i.get('quantity',1)}</td>"
            f"<td style='padding:4px 8px'>${float(i.get('price',0)):.2f}</td>"
            f"</tr>"
            for i in items
        )
    elif stripe_line_items:
        # Fallback: use Stripe's expanded line_items (no emoji/size/color)
        def _li(li, attr, default=None):
            return getattr(li, attr, None) if not isinstance(li, dict) else li.get(attr, default)
        items_html = "".join(
            f"<tr>"
            f"<td style='padding:4px 8px'>{_li(li,'description','')}</td>"
            f"<td style='padding:4px 8px'>—</td>"
            f"<td style='padding:4px 8px'>×{_li(li,'quantity',1)}</td>"
            f"<td style='padding:4px 8px'>${(_li(li,'amount_subtotal',0) or 0) / 100:.2f}</td>"
            f"</tr>"
            for li in stripe_line_items
        )
    else:
        items_html = "<tr><td colspan='4' style='padding:4px 8px;color:#888'>Item details unavailable</td></tr>"

    addr_line = ", ".join(filter(None, [
        shipping.get("line1"), shipping.get("line2"),
        shipping.get("city"), shipping.get("state"),
        shipping.get("zip"), shipping.get("country"),
    ]))

    html = f"""
    <html><body style="font-family:sans-serif;color:#333;max-width:600px">
    <h2>💎 New jewelry order received!</h2>
    <p><strong>Order ID:</strong> {order_id}<br>
       <strong>Customer:</strong> {customer}<br>
       <strong>Ship to:</strong> {order.get('shipping_name','')} — {addr_line}</p>
    <table style="border-collapse:collapse;width:100%">
      <thead><tr style="background:#f5f0f8">
        <th style="padding:6px 8px;text-align:left">Item</th>
        <th style="padding:6px 8px;text-align:left">Options</th>
        <th style="padding:6px 8px;text-align:left">Qty</th>
        <th style="padding:6px 8px;text-align:left">Price</th>
      </tr></thead>
      <tbody>{items_html}</tbody>
    </table>
    <p style="margin-top:16px"><strong>Total charged: ${float(total):.2f}</strong></p>
    <p style="color:#888;font-size:12px">Whimsy Jewels · jewelry.whimsy-crafts.com</p>
    </body></html>
    """

    try:
        _ses.send_email(
            Source=FROM_ADDRESS,
            Destination={"ToAddresses": _owner_recipients()},
            Message={
                "Subject": {"Data": f"New jewelry order #{order_id[:8]} — ${float(total):.2f}"},
                "Body": {"Html": {"Data": html}},
            },
        )
    except Exception as e:
        print(f"[email] Failed to send order notification: {e}")


def send_customer_confirmation(order: dict) -> None:
    """Send an order confirmation email to the customer."""
    customer_email = order.get("customer_email")
    if not customer_email:
        return

    order_id      = order.get("order_id", "—")
    total         = order.get("total", 0)
    items         = order.get("items", [])
    shipping      = order.get("shipping_address", {})
    shipping_name = order.get("shipping_name", "there")

    items_html = "".join(
        f"<tr>"
        f"<td style='padding:4px 8px'>{i.get('emoji','')} {i.get('name','')}</td>"
        f"<td style='padding:4px 8px'>{i.get('size','')} / {i.get('color','')}</td>"
        f"<td style='padding:4px 8px'>×{i.get('quantity',1)}</td>"
        f"<td style='padding:4px 8px'>${i.get('price',0)}</td>"
        f"</tr>"
        for i in items
    ) if items else "<tr><td colspan='4' style='padding:4px 8px;color:#888'>Item details unavailable</td></tr>"

    addr_line = ", ".join(filter(None, [
        shipping.get("line1"), shipping.get("line2"),
        shipping.get("city"), shipping.get("state"),
        shipping.get("zip"), shipping.get("country"),
    ]))

    html = f"""
    <html><body style="font-family:sans-serif;color:#333;max-width:600px">
    <h2>💎 Thank you for your order!</h2>
    <p>Hi {shipping_name},<br>We've received your order and will ship it soon.</p>
    <p><strong>Order ID:</strong> {order_id[:8]}<br>
       <strong>Ship to:</strong> {addr_line}</p>
    <table style="border-collapse:collapse;width:100%">
      <thead><tr style="background:#f5f0f8">
        <th style="padding:6px 8px;text-align:left">Item</th>
        <th style="padding:6px 8px;text-align:left">Options</th>
        <th style="padding:6px 8px;text-align:left">Qty</th>
        <th style="padding:6px 8px;text-align:left">Price</th>
      </tr></thead>
      <tbody>{items_html}</tbody>
    </table>
    <p style="margin-top:16px"><strong>Total charged: ${float(total):.2f}</strong></p>
    <p>Questions? Reply to this email or visit <a href="https://jewelry.whimsy-crafts.com">jewelry.whimsy-crafts.com</a>.</p>
    <p style="color:#888;font-size:12px">Whimsy Jewels · jewelry.whimsy-crafts.com</p>
    </body></html>
    """

    try:
        _ses.send_email(
            Source=FROM_ADDRESS,
            Destination={"ToAddresses": [customer_email]},
            Message={
                "Subject": {"Data": f"Your Whimsy Jewels order #{order_id[:8]}"},
                "Body": {"Html": {"Data": html}},
            },
        )
    except Exception as e:
        print(f"[email] Failed to send customer confirmation: {e}")
