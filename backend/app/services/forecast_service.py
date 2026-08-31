from typing import Optional

from sqlalchemy.orm import Session

from app.models.market_price import MarketPrice


def calculate_forecast(
    db: Session,
    crop: str,
    market: Optional[str] = None,
    location: Optional[str] = None,
    days: int = 7,
):
    """
    Forecasts a future price using existing Phase 2 market_prices data.
    No duplicate price table is created.
    """

    query = db.query(MarketPrice).filter(
        MarketPrice.crop.ilike(crop)
    )

    if market:
        query = query.filter(MarketPrice.market.ilike(market))

    if location:
        query = query.filter(MarketPrice.location.ilike(location))

    prices = query.order_by(
        MarketPrice.price_date.desc()
    ).limit(7).all()

    if not prices:
        return None

    prices = list(reversed(prices))

    current_price = prices[-1].price
    price_values = [item.price for item in prices]

    # Simple trend calculation
    if len(price_values) >= 2:
        changes = [
            price_values[i] - price_values[i - 1]
            for i in range(1, len(price_values))
        ]
        average_change = sum(changes) / len(changes)
    else:
        average_change = 0

    forecast_price = current_price + (
        average_change * days
    )

    if average_change > 0:
        trend = "up"
    elif average_change < 0:
        trend = "down"
    else:
        trend = "stable"

    confidence = min(
        0.95,
        0.50 + (len(price_values) * 0.05)
    )

    return {
        "crop": crop,
        "market": market or prices[-1].market,
        "location": location or prices[-1].location,
        "current_price": round(current_price, 2),
        "forecast_price": round(forecast_price, 2),
        "days": days,
        "trend": trend,
        "confidence": round(confidence, 2),
        "data_points_used": len(price_values),
    }