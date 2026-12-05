from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum

from app.config import settings
from app.routers import products, orders, payments, admin, contact, events

app = FastAPI(title="Whimsy Jewels API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://jewelry.whimsy-crafts.com",
        "http://localhost:5173",
        "http://localhost:3000",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products.router, prefix="/products", tags=["products"])
app.include_router(orders.router,   prefix="/orders",   tags=["orders"])
app.include_router(payments.router, prefix="/payments", tags=["payments"])
app.include_router(admin.router,    prefix="/admin",    tags=["admin"])
app.include_router(contact.router,  prefix="/contact",  tags=["contact"])
app.include_router(events.router,   prefix="/events",   tags=["events"])


@app.get("/health")
def health():
    return {"status": "ok"}


_mangum = Mangum(app)


def handler(event, context):
    # Keep-warm ping from EventBridge Scheduler every 5 minutes, so visitors don't wait
    # ~2.5 s for a cold start. Answer it without touching FastAPI.
    if isinstance(event, dict) and event.get("warmup"):
        return {"warm": True}
    return _mangum(event, context)
