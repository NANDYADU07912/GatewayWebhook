import hmac
import hashlib
import os
from fastapi import FastAPI, Request, HTTPException
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

CASHFREE_WEBHOOK_SECRET = os.getenv("CASHFREE_WEBHOOK_SECRET")


def verify_signature(raw_body: bytes, received_signature: str) -> bool:
    computed_signature = hmac.new(
        CASHFREE_WEBHOOK_SECRET.encode(),
        raw_body,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(computed_signature, received_signature)


@app.post("/cashfree/webhook")
async def cashfree_webhook(request: Request):
    raw_body = await request.body()

    signature = request.headers.get("x-webhook-signature")
    if not signature:
        raise HTTPException(status_code=400, detail="Signature missing")

    if not verify_signature(raw_body, signature):
        raise HTTPException(status_code=403, detail="Invalid signature")

    payload = await request.json()

    event_type = payload.get("type")
    data = payload.get("data", {})

    order_id = data.get("order_id")
    payment_status = data.get("payment", {}).get("payment_status")
    amount = data.get("payment", {}).get("payment_amount")

    print("Webhook Received")
    print("Order ID:", order_id)
    print("Status:", payment_status)
    print("Amount:", amount)

    if payment_status == "SUCCESS":
        # 👉 YAHAN DB UPDATE / BOT NOTIFY LOGIC AAYEGA
        print(f"✅ Payment Success for {order_id}")

    elif payment_status == "FAILED":
        print(f"❌ Payment Failed for {order_id}")

    return {"status": "ok"}
