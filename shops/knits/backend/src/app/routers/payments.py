import uuid
from datetime import datetime, timezone
from decimal import Decimal

import stripe
from fastapi import APIRouter, HTTPException, Header, Request
from pydantic import BaseModel

from app.config import settings
from app.db.dynamodb import create_order, get_order, update_order
from app.email import send_order_notification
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
        metadata={"order_id": order_id},
        payment_intent_data={"metadata": {"order_id": order_id}},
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
        metadata = session.metadata or {}
        order_id = metadata.get("order_id") if isinstance(metadata, dict) else getattr(metadata, "order_id", None)
        if order_id:
            shipping    = session.shipping_details
            addr        = shipping.address if shipping else None
            total_cents = session.amount_total or 0
            update_order(order_id, {
                "status":                   "paid",
                "customer_email":           session.customer_email or "",
                "total":                    Decimal(str(total_cents / 100)),
                "stripe_payment_intent_id": session.payment_intent or "",
                "shipping_name":            (shipping.name if shipping else "") or "",
                "shipping_address": {
                    "line1":   (addr.line1    if addr else "") or "",
                    "line2":   (addr.line2    if addr else "") or "",
                    "city":    (addr.city     if addr else "") or "",
                    "state":   (addr.state    if addr else "") or "",
                    "zip":     (addr.postal_code if addr else "") or "",
                    "country": (addr.country  if addr else "") or "US",
                },
            })
            # Send shop owner notification
            order = get_order(order_id)
            if order:
                send_order_notification(order)

    return {"status": "ok"}
