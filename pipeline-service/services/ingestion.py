import os
import httpx
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert as pg_insert

from models.customer import Customer

FLASK_BASE_URL = os.getenv("FLASK_BASE_URL", "http://mock-server:5000")


def fetch_all_customers() -> list[dict]:
    all_customers = []
    page = 1
    limit = 10

    with httpx.Client(timeout=30) as client:
        while True:
            response = client.get(
                f"{FLASK_BASE_URL}/api/customers",
                params={"page": page, "limit": limit}
            )
            response.raise_for_status()
            payload = response.json()

            data = payload.get("data", [])
            all_customers.extend(data)

            total = payload.get("total", 0)
            if len(all_customers) >= total or not data:
                break

            page += 1

    return all_customers


def _parse_customer(raw: dict) -> dict:
    dob = raw.get("date_of_birth")
    if isinstance(dob, str) and dob:
        dob = date.fromisoformat(dob)
    else:
        dob = None

    created = raw.get("created_at")
    if isinstance(created, str) and created:
        created = datetime.fromisoformat(created.replace("Z", "+00:00"))
    else:
        created = None

    balance = raw.get("account_balance")
    if balance is not None:
        balance = Decimal(str(balance))

    return {
        "customer_id": raw["customer_id"],
        "first_name": raw["first_name"],
        "last_name": raw["last_name"],
        "email": raw["email"],
        "phone": raw.get("phone"),
        "address": raw.get("address"),
        "date_of_birth": dob,
        "account_balance": balance,
        "created_at": created,
    }


def upsert_customers(db: Session, customers: list[dict]) -> int:
    if not customers:
        return 0

    parsed = [_parse_customer(c) for c in customers]

    stmt = pg_insert(Customer).values(parsed)
    stmt = stmt.on_conflict_do_update(
        index_elements=["customer_id"],
        set_={
            "first_name": stmt.excluded.first_name,
            "last_name": stmt.excluded.last_name,
            "email": stmt.excluded.email,
            "phone": stmt.excluded.phone,
            "address": stmt.excluded.address,
            "date_of_birth": stmt.excluded.date_of_birth,
            "account_balance": stmt.excluded.account_balance,
            "created_at": stmt.excluded.created_at,
        }
    )
    db.execute(stmt)
    db.commit()
    return len(parsed)


def ingest_pipeline(db: Session) -> dict:
    customers = fetch_all_customers()
    records_processed = upsert_customers(db, customers)
    return {"status": "success", "records_processed": records_processed}
