import uuid
from datetime import datetime, timezone
from decimal import Decimal

import stripe
from fastapi import APIRouter, HTTPException, Header, Request
from pydantic import BaseModel

from app.config import settings
from app.db.dynamodb import create_order, get_order, get_product, update_order, update_product_status
from app.email import send_order_notification, send_customer_confirmation
from app.secrets import get_stripe_secret_key, get_stripe_webhook_secret

router = APIRouter()

BASE_URL              = "https://knits.whimsy-crafts.com"
SHIPPING_FLAT_CENTS   = 600    # $6.00
FREE_SHIPPING_CENTS   = 7500   # free on orders ≥ $75


# ── Request models ────────────────────────────────────────────────────────────

class CartItem(BaseModel):
    id: str
    name: str
    price: float
    quantity: int = 1
    size: str = ""
    color: str = ""
    emoji: str = ""


class CheckoutRequest(BaseModel):
    items: list[CartItem]
    customer_email: str = ""


# ── Checkout session ──────────────────────────────────────────────────────────

@router.post("/checkout-session")
def create_checkout_session(body: CheckoutRequest):
    stripe.api_key = get_stripe_secret_key()
    if not stripe.api_key:
        raise HTTPException(status_code=503, detail="Payments are not configured yet.")

    if not body.items:
        raise HTTPException(status_code=400, detail="Cart is empty.")

    # Price and availability come from the database, never from the browser: items are
    # one of a kind, and a cart saved in the browser may hold something that has since sold.
    for item in body.items:
        product = get_product(item.id)
        if product is None or product.get("status") != "for sale":
            raise HTTPException(
                status_code=409,
                detail=f'Sorry — "{item.name}" is no longer available. Please remove it from your cart.',
            )
        item.name = product["name"]
        item.price = float(product["price"])

    order_id = str(uuid.uuid4())
    subtotal_cents = sum(
        int(round(item.price * 100)) * item.quantity for item in body.items
    )

    # Build Stripe line items
    line_items = []
    for item in body.items:
        desc_parts = [p for p in [item.size, item.color] if p]
        line_items.append({
            "price_data": {
                "currency": "usd",
                "product_data": {
                    "name": item.name,
                    **({"description": " · ".join(desc_parts)} if desc_parts else {}),
                },
                "unit_amount": int(round(item.price * 100)),
            },
            "quantity": item.quantity,
        })

    # Shipping: free ≥ $75, otherwise $6
    if subtotal_cents >= FREE_SHIPPING_CENTS:
        shipping_rate = {
            "type": "fixed_amount",
            "fixed_amount": {"amount": 0, "currency": "usd"},
            "display_name": "Free shipping",
            "delivery_estimate": {
                "minimum": {"unit": "business_day", "value": 5},
                "maximum": {"unit": "business_day", "value": 10},
            },
        }
    else:
        shipping_rate = {
            "type": "fixed_amount",
            "fixed_amount": {"amount": SHIPPING_FLAT_CENTS, "currency": "usd"},
            "display_name": "Standard shipping (5–10 business days)",
            "delivery_estimate": {
                "minimum": {"unit": "business_day", "value": 5},
                "maximum": {"unit": "business_day", "value": 10},
            },
        }

    session_kwargs = dict(
        mode="payment",
        line_items=line_items,
        shipping_address_collection={"allowed_countries": ["US"]},
        shipping_options=[{"shipping_rate_data": shipping_rate}],
        success_url=f"{BASE_URL}/order/success?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{BASE_URL}/cart",
        metadata={"order_id": order_id, "shop": "knits"},
        payment_intent_data={"metadata": {"order_id": order_id, "shop": "knits"}},
    )
    if body.customer_email:
        session_kwargs["customer_email"] = body.customer_email

    try:
        session = stripe.checkout.Session.create(**session_kwargs)
    except stripe.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Persist pending order so we have a record even before webhook fires
    create_order({
        "order_id":         order_id,
        "stripe_session_id": session.id,
        "status":           "pending",
        "items":            [item.model_dump() for item in body.items],
        "subtotal":         Decimal(str(subtotal_cents / 100)),
        "total":            Decimal(str(subtotal_cents / 100)),   # updated by webhook
        "customer_email":   body.customer_email,
        "created_at":       datetime.now(timezone.utc).isoformat(),
    })

    return {"url": session.url, "order_id": order_id}


# ── Webhook ───────────────────────────────────────────────────────────────────

@router.post("/webhook")
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(None),
):
    payload = await request.body()

    try:
        event = stripe.Webhook.construct_event(
            payload, stripe_signature, get_stripe_webhook_secret()
        )
    except stripe.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    if event["type"] == "checkout.session.completed":
        session  = event["data"]["object"]

        # Stripe objects may be StripeObject (attr access) or plain dict
        def _s(obj, *keys, default=""):
            """Safely traverse nested Stripe object attributes or dict keys."""
            for key in keys:
                if obj is None:
                    return default
                if isinstance(obj, dict):
                    obj = obj.get(key)
                else:
                    obj = getattr(obj, key, None)
                if obj is None:
                    return default
            return obj or default

        metadata = getattr(session, "metadata", {}) or {}
        order_id = metadata.get("order_id") if isinstance(metadata, dict) \
                   else getattr(metadata, "order_id", None)
        shop = metadata.get("shop") if isinstance(metadata, dict) \
               else getattr(metadata, "shop", None)
        if shop and shop != "knits":
            print(f"[webhook] Skipping event for shop={shop!r} (this is knits)")
            return {"status": "ok"}

        if order_id:
            # Re-fetch the session to get fully populated shipping/customer fields
            stripe.api_key = get_stripe_secret_key()
            full             = stripe.checkout.Session.retrieve(
                session.id, expand=["line_items"]
            )
            customer_details = getattr(full, "customer_details", None)
            shipping_details = getattr(full, "shipping_details", None)

            # Address: prefer shipping_details, fall back to customer_details.address
            # (Stripe Link stores address in customer_details)
            addr = (
                getattr(shipping_details, "address", None)
                or getattr(customer_details, "address", None)
            )
            total_cents    = getattr(full, "amount_total", 0) or 0
            customer_email = (
                _s(customer_details, "email")
                or _s(full, "customer_email")
            )
            shipping_name  = (
                _s(shipping_details, "name")
                or _s(customer_details, "name")
            )

            update_order(order_id, {
                "status":                   "paid",
                "customer_email":           customer_email,
                "total":                    Decimal(str(total_cents / 100)),
                "stripe_payment_intent_id": _s(session, "payment_intent"),
                "shipping_name":            shipping_name,
                "shipping_address": {
                    "line1":   _s(addr, "line1"),
                    "line2":   _s(addr, "line2"),
                    "city":    _s(addr, "city"),
                    "state":   _s(addr, "state"),
                    "zip":     _s(addr, "postal_code"),
                    "country": _s(addr, "country") or "US",
                },
            })
            # Log full order details to CloudWatch so nothing is ever lost
            stripe_line_items = list(getattr(getattr(full, "line_items", None), "data", None) or [])
            print(f"[order] ORDER_ID={order_id}")
            print(f"[order] CUSTOMER={customer_email}  SHIP_TO={shipping_name}")
            addr_parts = [
                _s(addr, "line1"), _s(addr, "line2"),
                _s(addr, "city"), _s(addr, "state"),
                _s(addr, "postal_code"), _s(addr, "country"),
            ]
            print(f"[order] ADDRESS={', '.join(p for p in addr_parts if p)}")
            print(f"[order] TOTAL=${total_cents / 100:.2f}")
            for li in stripe_line_items:
                desc = getattr(li, "description", None) or (li.get("description","") if isinstance(li, dict) else "")
                qty  = getattr(li, "quantity",    1)    or (li.get("quantity",   1) if isinstance(li, dict) else 1)
                amt  = getattr(li, "amount_subtotal", 0) or (li.get("amount_subtotal", 0) if isinstance(li, dict) else 0)
                print(f"[order]   ITEM: {desc!r}  qty={qty}  subtotal=${(amt or 0)/100:.2f}")

            # Send shop owner notification
            order = get_order(order_id)
            if order:
                db_items = order.get("items", [])
                for i in db_items:
                    print(f"[order]   DB_ITEM: {i.get('name','')}  size={i.get('size','')}  color={i.get('color','')}  qty={i.get('quantity',1)}  price=${i.get('price',0)}")
                    if i.get("id"):
                        update_product_status(i["id"], "sold")
                        print(f"[order]   MARKED_SOLD: {i['id']}")
                send_order_notification(order, stripe_line_items=stripe_line_items)
                send_customer_confirmation(order)

    return {"status": "ok"}
