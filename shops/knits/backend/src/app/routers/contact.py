from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from app.email import _ses, FROM_ADDRESS
from app.config import settings

router = APIRouter()


class ContactMessage(BaseModel):
    product_id:   str
    product_name: str
    customer_name:  str = ""
    customer_email: str
    message: str


@router.post("")
def send_contact_message(body: ContactMessage):
    if not body.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    if not body.customer_email.strip():
        raise HTTPException(status_code=400, detail="Email is required.")

    sender_label = body.customer_name.strip() or body.customer_email
    subject = f"Question about: {body.product_name}"

    html = f"""
    <html><body style="font-family:sans-serif;color:#333;max-width:600px">
    <h2 style="color:#5c3d2e">💬 New message from a buyer</h2>
    <table style="margin-bottom:16px">
      <tr><th style="text-align:left;padding-right:12px">From</th>
          <td>{sender_label} &lt;{body.customer_email}&gt;</td></tr>
      <tr><th style="text-align:left;padding-right:12px">Item</th>
          <td><a href="https://knits.whimsy-crafts.com/product/{body.product_id}">{body.product_name}</a></td></tr>
    </table>
    <div style="background:#f9f5f0;border-left:4px solid #c8a98a;padding:12px 16px;border-radius:4px;white-space:pre-wrap">{body.message}</div>
    <p style="margin-top:20px">
      Reply directly to this email to respond to the buyer.
    </p>
    <p style="color:#aaa;font-size:12px">Whimsy Crafts · knits.whimsy-crafts.com</p>
    </body></html>
    """

    try:
        _ses.send_email(
            Source=FROM_ADDRESS,
            Destination={"ToAddresses": [settings.shop_email]},
            ReplyToAddresses=[body.customer_email],
            Message={
                "Subject": {"Data": subject},
                "Body":    {"Html": {"Data": html}},
            },
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not send message: {e}")

    return {"ok": True}
