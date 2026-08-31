from fastapi import APIRouter, HTTPException, Query

from app.schemas.weather import WeatherResponse
from app.services.weather_service import get_weather


router = APIRouter(
    prefix="/intelligence",
    tags=["Phase 4 - External Intelligence"]
)


@router.get(
    "/weather",
    response_model=WeatherResponse
)
def weather(
    location: str,
    forecast_days: int = Query(
        default=3,
        ge=1,
        le=14,
    ),
):
    try:
        return get_weather(
            location=location,
            forecast_days=forecast_days,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Weather service error: {str(exc)}",
        )