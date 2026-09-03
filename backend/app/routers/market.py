from app.services.market_data_service import fetch_market_prices
from datetime import date, timedelta
from statistics import mean, pstdev

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.market_price import MarketPrice
from app.models.user import User
from app.schemas.market_price import MarketPriceCreate


router = APIRouter(
    prefix="/market",
    tags=["Market Intelligence"]
)


@router.post("/prices")
def add_market_price(
    price_data: MarketPriceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admins can add market price data"
        )

    record = MarketPrice(
        **price_data.model_dump()
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "message": "Market price added",
        "price_id": record.id
    }


@router.get("/analysis/{crop}")
def market_analysis(
    crop: str,
    market: str,
    location: str,
    db: Session = Depends(get_db)
):
    today = date.today()
    records = db.query(MarketPrice).filter(
        func.lower(MarketPrice.crop) == crop.strip().lower(),
        func.lower(MarketPrice.market) == market.strip().lower(),
        func.lower(MarketPrice.location) == location.strip().lower(),
        MarketPrice.price_date <= today
    ).order_by(
        MarketPrice.price_date.asc()
    ).all()

    if not records:
        raise HTTPException(
            status_code=404,
            detail="No market price data found"
        )
    def get_period(days: int):
        start_date = today - timedelta(days=days - 1)

        return [
            r for r in records
            if r.price_date >= start_date
        ]

    def calculate_metrics(period_records):
        if not period_records:
            return {
                "count": 0,
                "average": None,
                "highest": None,
                "lowest": None,
                "volatility": None
            }

        prices = [
            r.price for r in period_records
        ]

        return {
            "count": len(prices),
            "average": round(mean(prices), 2),
            "highest": max(prices),
            "lowest": min(prices),
            "volatility": round(
                pstdev(prices),
                2
            ) if len(prices) > 1 else 0
        }

    seven = get_period(7)
    thirty = get_period(30)
    ninety = get_period(90)

    current = records[-1]

    recent_change = None
    trend = "stable"

    if len(records) >= 2:
        previous = records[-2].price

        recent_change = round(
            current.price - previous,
            2
        )

        if current.price > previous:
            trend = "increasing"
        elif current.price < previous:
            trend = "decreasing"

    season = {}

    for record in records:
        month = record.price_date.month

        if month not in season:
            season[month] = []

        season[month].append(record.price)

    seasonality = {
        str(month): round(mean(prices), 2)
        for month, prices in season.items()
    }

    arrivals = [
        r.arrivals
        for r in ninety
        if r.arrivals is not None
    ]

    return {
        "crop": crop,
        "market": market,
        "location": location,

        "current_price": current.price,
        "current_price_date": current.price_date,

        "seven_day": calculate_metrics(seven),
        "thirty_day": calculate_metrics(thirty),
        "ninety_day": calculate_metrics(ninety),

        "price_trend": trend,
        "recent_change": recent_change,

        "market_arrivals": {
            "average_90_day": round(
                mean(arrivals),
                2
            ) if arrivals else None,
            "latest": (
                current.arrivals
            )
        },

        "seasonality": seasonality,
        "price_history": [
          {
            "date": r.price_date,
            "price": r.price
           }
           for r in records
         ]
      }
@router.post("/import")
def import_market_prices(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admins can import market price data"
        )

    try:
        result = fetch_market_prices(db)

        return {
            "message": "Market prices imported successfully",
            **result
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Market data import failed: {str(e)}"
        )