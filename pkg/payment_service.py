import os
from urllib.parse import quote, urlsplit

import requests


PAYSTACK_API_URL = "https://api.paystack.co"


class PaystackError(Exception):
    pass


def _headers():
    secret_key = os.getenv("PAYSTACK_API_SECRET_KEY")
    if not secret_key:
        raise PaystackError(
            "Paystack is not configured. Set PAYSTACK_API_SECRET_KEY in the environment."
        )
    return {
        "Authorization": f"Bearer {secret_key}",
        "Content-Type": "application/json",
    }


def initialize_transaction(payment, email, callback_url):
    try:
        response = requests.post(
            f"{PAYSTACK_API_URL}/transaction/initialize",
            headers=_headers(),
            json={
                "email": email,
                "amount": payment.amount_kobo,
                "currency": payment.currency,
                "reference": payment.reference,
                "callback_url": callback_url,
                "metadata": {"order_id": payment.order_id},
            },
            timeout=(5, 30),
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise PaystackError("Could not connect to Paystack to start payment.") from exc
    except ValueError as exc:
        raise PaystackError("Paystack returned an invalid initialization response.") from exc

    if (
        not isinstance(payload, dict)
        or payload.get("status") is not True
        or not isinstance(payload.get("data"), dict)
    ):
        raise PaystackError("Paystack did not return a valid payment checkout link.")

    data = payload["data"]
    authorization_url = data.get("authorization_url")
    if not isinstance(authorization_url, str) or data.get("reference") != payment.reference:
        raise PaystackError("Paystack did not return a valid payment checkout link.")

    parsed_url = urlsplit(authorization_url)
    if parsed_url.scheme != "https" or parsed_url.netloc != "checkout.paystack.com":
        raise PaystackError("Paystack did not return a valid payment checkout link.")

    return authorization_url


def verify_transaction(payment):
    try:
        response = requests.get(
            f"{PAYSTACK_API_URL}/transaction/verify/{quote(payment.reference, safe='')}",
            headers=_headers(),
            timeout=(5, 30),
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise PaystackError("Could not connect to Paystack to verify payment.") from exc
    except ValueError as exc:
        raise PaystackError("Paystack returned an invalid verification response.") from exc

    data = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(payload, dict) or payload.get("status") is not True or not isinstance(data, dict):
        raise PaystackError("Paystack could not verify this transaction.")

    if (
        data.get("reference") != payment.reference
        or data.get("amount") != payment.amount_kobo
        or data.get("currency") != payment.currency
    ):
        raise PaystackError("Paystack transaction details do not match this order.")

    transaction_status = data.get("status")
    if transaction_status == "success":
        return True
    if transaction_status in ("failed", "abandoned"):
        return False
    raise PaystackError("Paystack has not completed this transaction yet.")
