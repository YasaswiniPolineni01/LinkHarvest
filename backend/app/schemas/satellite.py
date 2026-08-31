from pydantic import BaseModel


class SatelliteConditionResponse(BaseModel):
    location: str
    mean_ndvi: float
    minimum_ndvi: float
    maximum_ndvi: float
    condition: str
    satellite_date: str
    cloud_cover: float | None