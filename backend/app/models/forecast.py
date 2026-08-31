from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class CropForecast(Base):
    __tablename__ = "crop_forecasts"

    id = Column(Integer, primary_key=True, index=True)

    farmer_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    crop = Column(String, nullable=False)

    predicted_yield = Column(
        Float,
        nullable=True
    )

    forecast_date = Column(
        Date,
        nullable=True
    )

    notes = Column(
        String,
        nullable=True
    )

    farmer = relationship(
        "User",
        backref="crop_forecasts"
    )