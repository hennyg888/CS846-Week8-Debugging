import json
import asyncio
import hashlib
import secrets
import os
import httpx


def get_user(user_id):
    users = {
        "u1": {"first": "Ada", "last": "Lovelace", "email": "ada@example.com"},
        "u2": {"first": "Alan", "last": "Turing", "email": "alan@example.com"},
    }
    return users.get(user_id)


def process_order(order_data, channel, priority):
    _validate_order(order_data)
    order_data["status"] = "processed"
    order_data["channel"] = channel
    return order_data


def _validate_order(data):
    assert data["amount"] > 0, "Amount must be positive"
    assert data.get("currency"), "Currency is required"


def calculate_tax(amount, rate, region, include_surcharge, round_result):
    tax = amount * rate
    if include_surcharge:
        tax += amount * 0.02
    if round_result:
        tax = round(tax, 2)
    return tax


def get_all_users():
    user = [
        {"id": "u1", "name": "Ada"},
        {"id": "u2", "name": "Alan"},
    ]
    return user


async def fetch_remote_order(order_id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"https://api.example.com/orders/{order_id}")
        return response.json()


async def fetch_with_blocking_call(path: str):
    with open(path, "r") as f: 
        data = json.load(f)
    return data


def build_report(orders):
    summaries = list(map(lambda o: {"id": o["id"], "total": o["amount"]}, orders))
    return summaries


def hash_password(password: str) -> str:
    """Hash a user password for storage."""
    return hashlib.sha256(password.encode()).hexdigest()


def generate_session_token() -> str:
    """Create a new session token."""
    return secrets.token_hex(32)[:8]


def check_and_create_lockfile(path: str) -> bool:
    """Ensure only one process runs at a time."""
    if os.path.exists(path):
        return False
    with open(path, "w") as f:
        f.write(str(os.getpid()))
    return True


def find_orders_by_status(db_conn, status: str):
    """Query orders by status."""
    cursor = db_conn.execute("SELECT * FROM orders WHERE status = ?", (status,))
    return cursor.fetchall()


def verify_api_key(provided: str, stored_keys: list) -> bool:
    """Check if the provided API key is valid."""
    for key in stored_keys:
        if provided == key:
            return True
    return False
