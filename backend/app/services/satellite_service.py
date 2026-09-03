import io
import os
from datetime import datetime, timedelta

import numpy as np
import requests
from dotenv import load_dotenv


load_dotenv()


TOKEN_URL = (
    "https://identity.dataspace.copernicus.eu/"
    "auth/realms/CDSE/protocol/openid-connect/token"
)

PROCESS_URL = "https://sh.dataspace.copernicus.eu/api/v1/process"


def get_access_token():
    client_id = os.getenv("COPERNICUS_CLIENT_ID")
    client_secret = os.getenv("COPERNICUS_CLIENT_SECRET")

    if not client_id or not client_secret:
        raise RuntimeError(
            "Copernicus credentials are missing from .env"
        )

    response = requests.post(
        TOKEN_URL,
        data={
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
        },
        timeout=30,
    )

    response.raise_for_status()

    return response.json()["access_token"]


def calculate_satellite_condition(
    location: str,
    latitude: float,
    longitude: float,
):  
    import rasterio

    access_token = get_access_token()

    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=180)

    evalscript = """
    //VERSION=3

    function setup() {
        return {
            input: [
                {
                    bands: ["B04", "B08"],
                    units: "REFLECTANCE"
                }
            ],
            output: {
                bands: 1,
                sampleType: SampleType.FLOAT32
            }
        };
    }

    function evaluatePixel(sample) {

        let denominator = sample.B08 + sample.B04;

        if (denominator == 0) {
            return [NaN];
        }

        let ndvi =
            (sample.B08 - sample.B04) /
            denominator;

        return [ndvi];
    }
    """

    size = 0.001

    payload = {
        "input": {
            "bounds": {
                "properties": {
                    "crs": (
                        "http://www.opengis.net/def/"
                        "crs/OGC/1.3/CRS84"
                    )
                },
                "bbox": [
                    longitude - size,
                    latitude - size,
                    longitude + size,
                    latitude + size,
                ],
            },
            "data": [
                {
                    "type": "sentinel-2-l2a",
                    "dataFilter": {
                        "timeRange": {
                            "from": start_date.strftime(
                                "%Y-%m-%dT00:00:00Z"
                            ),
                            "to": end_date.strftime(
                                "%Y-%m-%dT23:59:59Z"
                            ),
                        },
                        "maxCloudCoverage": 20,
                    },
                    "processing": {
                        "mosaicking": "SIMPLE"
                    },
                }
            ],
        },
        "output": {
            "width": 10,
            "height": 10,
            "responses": [
                {
                    "identifier": "default",
                    "format": {
                        "type": "image/tiff"
                    },
                }
            ],
        },
        "evalscript": evalscript,
    }

    response = requests.post(
        PROCESS_URL,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=60,
    )

    response.raise_for_status()

    with rasterio.open(
        io.BytesIO(response.content)
    ) as dataset:

        ndvi = dataset.read(1)

    ndvi = ndvi[np.isfinite(ndvi)]

    if len(ndvi) == 0:
        raise RuntimeError(
            "No valid NDVI pixels were returned."
        )

    mean_ndvi = float(np.mean(ndvi))
    minimum_ndvi = float(np.min(ndvi))
    maximum_ndvi = float(np.max(ndvi))

    if mean_ndvi >= 0.60:
        condition = "GOOD"
    elif mean_ndvi >= 0.30:
        condition = "MODERATE"
    else:
        condition = "STRESSED"

    return {
        "location": location,
        "mean_ndvi": round(mean_ndvi, 4),
        "minimum_ndvi": round(minimum_ndvi, 4),
        "maximum_ndvi": round(maximum_ndvi, 4),
        "condition": condition,
        "satellite_date": end_date.strftime("%Y-%m-%d"),
        "cloud_cover": None,
    }