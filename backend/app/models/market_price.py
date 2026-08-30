from sqlalchemy import Column, Integer, String, Float, Date

from app.core.database import Base


class MarketPrice(Base):
    __tablename__ = "market_prices"

    id = Column(Integer, primary_key=True, index=True)

    crop = Column(String, nullable=False)
    market = Column(String, nullable=False)
    location = Column(String, nullable=False)

    price = Column(Float, nullable=False)
    arrivals = Column(Float, nullable=True)

    price_date = Column(Date, nullable=False)