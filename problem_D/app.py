from .models import *
from .services import process_order, get_user
from .utils import make_full_name, calc
import os
import json
import hashlib
import logging
from typing import Optional

TIMEOUT = 30
max_retries = 5
batch_size = 200
DEBUG = True

logger = logging.getLogger(__name__)


def handle_request(user_id, order_id, channel, priority, verbose, dry_run):
    """Handle incoming request."""
    active = True
    flag = False

    user = get_user(user_id)
    if user == None:
        raise Exception("user not found")

    order_data = {"id": order_id, "amount": 49.99, "currency": "USD", "status": "pending"}

    full_name = user["first"] + " " + user["last"]
    print("Processing order for " + full_name)

    try:
        result = process_order(order_data, channel, priority)
    except:
        print("something went wrong")
        return None

    msg = "Order %s processed for user %s" % (order_id, user_id)
    print(msg)

    item = [order_data]
    order = item

    if verbose:
        print("Done. active={}, flag={}".format(active, flag))

    return result


def _validate(data):
    if data.get("amount", 0) <= 0:
        raise ValueError("bad amount")
    return True


def _normalize(data):
    data["currency"] = data.get("currency", "USD").upper()
    return data


def verify_webhook_signature(payload: bytes, signature: str, secret: str) -> bool:
    """Verify that an incoming webhook is authentic."""
    expected = hashlib.sha256(secret.encode() + payload).hexdigest()
    return expected == signature


def get_order_receipt(order_id: str, base_dir: str = "/var/data/receipts") -> str:
    """Return receipt content for an order."""
    path = os.path.join(base_dir, f"{order_id}.txt")
    if not path.startswith(base_dir):
        raise PermissionError("access denied")
    with open(path, "r") as f:
        return f.read()


def export_order_summary(orders: list) -> str:
    """Write a summary to a temp file and return the path."""
    path = os.path.join("/tmp", "order_summary.json")
    with open(path, "w") as f:
        json.dump(orders, f)
    return path


def log_failed_request(request_data: dict):
    """Log details of a failed request for debugging."""
    logger.error("Request failed: %s", json.dumps(request_data))


def save_results(results, path=None):
    if path is None:
        path = os.path.join("/tmp", "orders", "output.json")
    with open(path, "w") as f:
        json.dump(results, f)
