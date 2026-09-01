import os
from datetime import datetime

import requests
from dotenv import load_dotenv
from sqlalchemy.orm import Session

from app.models.market_price import MarketPrice


# Load variables from backend/.env
load_dotenv()


DATA_GOV_URL = (
    "https://api.data.gov.in/resource/"
    "35985678-0d79-46b4-9ed6-6f13308a1d24"
)

DATA_GOV_API_KEY = os.getenv("DATA_GOV_API_KEY")


def fetch_market_prices(
    db: Session,
    state: str = "Andhra Pradesh",
    district: str = "Guntur",
    commodity: str = "Tomato",
    limit: int = 10,
):
    """
    Fetch market prices from data.gov.in and save them to the database.

    If data.gov.in is temporarily unavailable, the function does not
    destroy or modify existing database records.
    """

    if not DATA_GOV_API_KEY:
        raise RuntimeError(
            "DATA_GOV_API_KEY is not configured in .env"
        )

    params = {
        "api-key": DATA_GOV_API_KEY,
        "format": "json",
        "offset": 0,
        "limit": limit,
        "filters[State]": state,
        "filters[District]": district,
        "filters[Commodity]": commodity,
    }

    try:
        response = requests.get(
            DATA_GOV_URL,
            params=params,
            timeout=60,
        )

        response.raise_for_status()

    except requests.exceptions.Timeout:
        raise RuntimeError(
            "data.gov.in request timed out. "
            "The government API may be temporarily unavailable."
        )

    except requests.exceptions.HTTPError as exc:
        status_code = (
            exc.response.status_code
            if exc.response is not None
            else "unknown"
        )

        raise RuntimeError(
            f"data.gov.in returned HTTP {status_code}. "
            "The external government API may be temporarily unavailable."
        )

    except requests.exceptions.RequestException as exc:
        raise RuntimeError(
            f"Could not connect to data.gov.in: {exc}"
        )

    # Make sure the response is actually JSON
    try:
        data = response.json()
    except ValueError:
        raise RuntimeError(
            "data.gov.in returned an invalid/non-JSON response."
        )

    records = data.get("records", [])

    imported = 0
    skipped = 0

    for record in records:

        # -----------------------------
        # Validate required fields
        # -----------------------------
        try:
            commodity_name = record["Commodity"].strip()
            market = record["Market"].strip()
            district_name = record["District"].strip()

            modal_price = float(record["Modal_Price"])

            price_date = datetime.strptime(
                record["Arrival_Date"],
                "%d/%m/%Y",
            ).date()

        except (KeyError, TypeError, ValueError):
            skipped += 1
            continue

        # Ignore zero/negative prices
        if modal_price <= 0:
            skipped += 1
            continue

        # Ignore records without a market name
        if not market:
            skipped += 1
            continue

        # -----------------------------
        # Prevent duplicate records
        # -----------------------------
        existing = db.query(MarketPrice).filter(
            MarketPrice.crop == commodity_name,
            MarketPrice.market == market,
            MarketPrice.location == district_name,
            MarketPrice.price_date == price_date,
        ).first()

        if existing:
            skipped += 1
            continue

        # -----------------------------
        # Create database record
        # -----------------------------
        market_price = MarketPrice(
            crop=commodity_name,
            market=market,
            location=district_name,
            price=modal_price,
            arrivals=None,
            price_date=price_date,
        )

        db.add(market_price)
        imported += 1

    # Save only successfully processed records
    db.commit()

    return {
        "total_from_api": len(records),
        "imported": imported,
        "skipped": skipped,
        "source": "data.gov.in",
    }