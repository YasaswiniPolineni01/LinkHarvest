from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class CropRecord(Base):
    __tablename__ = "crop_records"

    id = Column(Integer, primary_key=True, index=True)

    farmer_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    crop = Column(String, nullable=False)
    variety = Column(String, nullable=True)

    quantity = Column(Float, nullable=False)
    expected_harvest_date = Column(Date, nullable=True)
    crop_stage = Column(String, nullable=True)

    location = Column(String, nullable=False)
    expected_quality = Column(String, nullable=True)

    available_quantity = Column(Float, nullable=False, default=0)
    held_quantity = Column(Float, nullable=False, default=0)

    desired_selling_price = Column(Float, nullable=True)

    farmer = relationship("User", backref="crop_records")