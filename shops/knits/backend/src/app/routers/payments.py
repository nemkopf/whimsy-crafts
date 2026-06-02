import stripe
from fastapi import APIRouter, HTTPException, Header, Request
from pydantic import BaseModel

from app.config import settings
from app.db.dynamodb import update_order_status

stripe.api_key = settings.stripe_secret_key

router = APIRouter()


class PaymentIntentRequest(BaseModel):
    amount: int
    currency: str = "usd"
    order_id: str


@router.post("/create-intent")
def create_payment_intent(body: PaymentIntentRequest):
    try:
        intent = stripe.PaymentIntent.create(
            amount=body.amount,
            currency=body.currency,
            metadata={"order_id": body.order_id},
        )
        return {"client_secret": intent.client_secret}
    except stripe.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/webhook")
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(None),
):
    payload = await request.body()

    try:
        event = stripe.Webhook.construct_event(
            payload, stripe_signature, settings.stripe_webhook_secret
        )
    except stripe.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    if event["type"] == "payment_intent.succeeded":
        payment_intent = event["data"]["object"]
        order_id = payment_intent["metadata"]["order_id"]
        update_order_status(order_id, "paid")

    return {"status": "ok"}
