import os
from typing import Optional

import requests
from dotenv import load_dotenv


load_dotenv()


WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
WEATHER_API_URL = "https://api.weatherapi.com/v1/forecast.json"


def get_weather(
    location: str,
    forecast_days: int = 3,
):
    if not WEATHER_API_KEY:
        raise ValueError("WEATHER_API_KEY is not configured")

    params = {
        "key": WEATHER_API_KEY,
        "q": location,
        "days": forecast_days,
        "aqi": "no",
        "alerts": "yes",
    }

    response = requests.get(
        WEATHER_API_URL,
        params=params,
        timeout=10,
    )

    response.raise_for_status()

    data = response.json()

    current = data["current"]
    location_data = data["location"]

    forecast = data.get("forecast", {}).get("forecastday", [])

    rain_probability = None
    rain_amount_mm = None
    forecast_date = None

    if forecast:
        first_day = forecast[0]
        forecast_date = first_day["date"]

        day_data = first_day["day"]

        rain_probability = day_data.get(
            "daily_chance_of_rain"
        )

        rain_amount_mm = day_data.get(
            "totalprecip_mm"
        )

    alerts = []

    for alert in data.get("alerts", {}).get("alert", []):
        headline = alert.get("headline")

        if headline:
            alerts.append(headline)

    return {
        "location": (
            f"{location_data['name']}, "
            f"{location_data['region']}, "
            f"{location_data['country']}"
        ),
        "temperature_c": current["temp_c"],
        "condition": current["condition"]["text"],
        "rain_probability": rain_probability,
        "rain_amount_mm": rain_amount_mm,
        "forecast_date": forecast_date,
        "alerts": alerts,
    }