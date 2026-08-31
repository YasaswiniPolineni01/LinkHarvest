from sqlalchemy.orm import Session

from app.services.forecast_service import calculate_forecast


def generate_decision(
    db: Session,
    crop: str,
    market: str = None,
    location: str = None,
    days: int = 7,
):
    """
    Generates SELL, HOLD, or WAIT recommendation
    using the Phase 2 market price data forecast.
    """

    forecast = calculate_forecast(
        db=db,
        crop=crop,
        market=market,
        location=location,
        days=days,
    )

    if not forecast:
        return {
            "decision": "NO_DATA",
            "reason": (
                "No market price data is available for this crop "
                "with the selected filters."
            ),
            "forecast": None,
        }

    current_price = forecast["current_price"]
    forecast_price = forecast["forecast_price"]
    trend = forecast["trend"]

    price_difference = forecast_price - current_price

    if current_price > 0:
        percentage_change = (
            price_difference / current_price
        ) * 100
    else:
        percentage_change = 0

    if trend == "up" and percentage_change >= 2:
        decision = "HOLD"
        reason = (
            f"Prices are forecast to increase by "
            f"{percentage_change:.2f}%. Holding the crop may "
            f"provide a better selling price."
        )

    elif trend == "down" and percentage_change <= -2:
        decision = "SELL"
        reason = (
            f"Prices are forecast to decrease by "
            f"{abs(percentage_change):.2f}%. Selling now may "
            f"help avoid a lower future price."
        )

    else:
        decision = "WAIT"
        reason = (
            "The forecast shows a relatively stable market price. "
            "Monitor additional market data before making a decision."
        )

    return {
        "decision": decision,
        "reason": reason,
        "current_price": current_price,
        "forecast_price": forecast_price,
        "percentage_change": round(percentage_change, 2),
        "trend": trend,
        "confidence": forecast["confidence"],
        "data_points_used": forecast["data_points_used"],
    }