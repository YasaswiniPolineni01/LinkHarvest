from datetime import date, datetime

import requests
from sqlalchemy.orm import Session

from app.models.market_price import MarketPrice


AGMARKNET_FILTERS_URL = (
    "https://api.agmarknet.gov.in/v1/daily-price-arrival/filters"
)

AGMARKNET_DATE_WISE_URL = (
    "https://api.agmarknet.gov.in/v1/"
    "prices-and-arrivals/date-wise/specific-commodity"
)

AGMARKNET_HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://agmarknet.gov.in",
    "Referer": "https://agmarknet.gov.in/",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/135.0.0.0 Safari/537.36"
    ),
}


def _get_filters():
    """Fetch Agmarknet filter information."""

    try:
        response = requests.get(
            AGMARKNET_FILTERS_URL,
            headers=AGMARKNET_HEADERS,
            timeout=60,
        )

        response.raise_for_status()
        data = response.json()

    except requests.exceptions.Timeout:
        raise RuntimeError(
            "Agmarknet request timed out."
        )

    except requests.exceptions.HTTPError as exc:
        status_code = (
            exc.response.status_code
            if exc.response is not None
            else "unknown"
        )

        raise RuntimeError(
            f"Agmarknet returned HTTP {status_code}."
        )

    except requests.exceptions.RequestException as exc:
        raise RuntimeError(
            f"Could not connect to Agmarknet: {exc}"
        )

    except ValueError:
        raise RuntimeError(
            "Agmarknet returned invalid JSON."
        )

    if not data.get("status"):
        raise RuntimeError(
            "Agmarknet did not return filter data."
        )

    return data.get("data", {})


def _find_commodity_id(filters, commodity_name):
    """Find Agmarknet commodity ID."""

    for commodity in filters.get("cmdt_data", []):
        name = str(
            commodity.get("cmdt_name", "")
        ).strip().lower()

        if name == commodity_name.strip().lower():
            return commodity.get("cmdt_id")

    raise RuntimeError(
        f"Commodity '{commodity_name}' was not found."
    )


def _find_state_id(filters, state_name):
    """Find Agmarknet state ID."""

    for state in filters.get("state_data", []):
        name = str(
            state.get("state_name", "")
        ).strip().lower()

        if name == state_name.strip().lower():
            return state.get("state_id")

    raise RuntimeError(
        f"State '{state_name}' was not found."
    )


def _fetch_month(
        year,
        month,
        state_id,
        commodity_id,
):
    """Fetch one month of daily commodity prices."""

    params = {
        "year": year,
        "month": month,
        "stateId": state_id,
        "commodityId": commodity_id,
        "includeExcel": "false",
    }

    try:
        response = requests.get(
            AGMARKNET_DATE_WISE_URL,
            params=params,
            headers=AGMARKNET_HEADERS,
            timeout=90,
        )

        response.raise_for_status()
        data = response.json()

    except requests.exceptions.Timeout:
        raise RuntimeError(
            f"Agmarknet timed out for {year}-{month:02d}."
        )

    except requests.exceptions.HTTPError as exc:
        status_code = (
            exc.response.status_code
            if exc.response is not None
            else "unknown"
        )

        raise RuntimeError(
            f"Agmarknet returned HTTP {status_code} "
            f"for {year}-{month:02d}."
        )

    except requests.exceptions.RequestException as exc:
        raise RuntimeError(
            f"Could not fetch Agmarknet data for "
            f"{year}-{month:02d}: {exc}"
        )

    except ValueError:
        raise RuntimeError(
            f"Invalid JSON returned for {year}-{month:02d}."
        )

    if not data.get("success"):
        return []

    return data.get("markets", [])


def _parse_date(value):
    """Convert DD/MM/YYYY into a Python date."""

    try:
        return datetime.strptime(
            value,
            "%d/%m/%Y",
        ).date()

    except (TypeError, ValueError):
        return None


def fetch_market_prices(
        db: Session,
        state: str = "Andhra Pradesh",
        district: str = "Guntur",
        commodity: str = "Tomato",
):
    """
    Import recent Agmarknet market data.

    The current Agmarknet endpoint provides state-level
    market results. Therefore location is stored as the
    actual state rather than incorrectly assigning every
    returned market to Guntur.

    Four months are fetched to support 7/30/90-day analysis.
    """

    today = date.today()

    # --------------------------------------------------
    # Get IDs from Agmarknet
    # --------------------------------------------------

    filters = _get_filters()

    commodity_id = _find_commodity_id(
        filters,
        commodity,
    )

    state_id = _find_state_id(
        filters,
        state,
    )

    # --------------------------------------------------
    # Calculate current month + previous 3 months
    # --------------------------------------------------

    months = []

    year = today.year
    month = today.month

    for _ in range(4):
        months.append((year, month))

        month -= 1

        if month == 0:
            month = 12
            year -= 1

    months.reverse()

    imported = 0
    skipped = 0
    total_from_api = 0

    # --------------------------------------------------
    # Fetch each month
    # --------------------------------------------------

    for year, month in months:

        markets = _fetch_month(
            year=year,
            month=month,
            state_id=state_id,
            commodity_id=commodity_id,
        )

        for market_data in markets:

            market_name = str(
                market_data.get("marketName", "")
            ).strip()

            if not market_name:
                continue

            for day_data in market_data.get("dates", []):

                arrival_date = _parse_date(
                    day_data.get("arrivalDate")
                )

                if arrival_date is None:
                    skipped += 1
                    continue

                # Never import future dates.
                if arrival_date > today:
                    skipped += 1
                    continue

                total_arrivals = day_data.get(
                    "total_arrivals"
                )

                rows = day_data.get("data", [])

                if not rows:
                    skipped += 1
                    continue

                for row in rows:

                    total_from_api += 1

                    modal_price = row.get(
                        "modalPrice"
                    )

                    arrivals = row.get(
                        "arrivals",
                        total_arrivals,
                    )

                    # ----------------------------------
                    # Validate price
                    # ----------------------------------

                    try:
                        modal_price = float(modal_price)

                    except (TypeError, ValueError):
                        skipped += 1
                        continue

                    if modal_price <= 0:
                        skipped += 1
                        continue

                    # ----------------------------------
                    # Validate arrivals
                    # ----------------------------------

                    if arrivals is not None:

                        try:
                            arrivals = float(arrivals)

                        except (TypeError, ValueError):
                            arrivals = None

                    # ----------------------------------
                    # IMPORTANT
                    #
                    # This endpoint is state-wide.
                    # Do NOT label all markets Guntur.
                    # ----------------------------------

                    location = state

                    # ----------------------------------
                    # Duplicate check
                    # ----------------------------------

                    existing = db.query(MarketPrice).filter(
                        MarketPrice.crop == commodity,
                        MarketPrice.market == market_name,
                        MarketPrice.location == location,
                        MarketPrice.price_date == arrival_date,
                        ).first()

                    if existing:
                        skipped += 1
                        continue

                    # ----------------------------------
                    # Create database record
                    # ----------------------------------

                    market_price = MarketPrice(
                        crop=commodity,
                        market=market_name,
                        location=location,
                        price=modal_price,
                        arrivals=arrivals,
                        price_date=arrival_date,
                    )

                    db.add(market_price)
                    imported += 1

    # --------------------------------------------------
    # Commit
    # --------------------------------------------------

    db.commit()

    return {
        "total_from_api": total_from_api,
        "imported": imported,
        "skipped": skipped,
        "source": "Agmarknet",
        "state": state,
        "requested_district": district,
        "commodity": commodity,
        "months_fetched": [
            f"{year}-{month:02d}"
            for year, month in months
        ],
    }