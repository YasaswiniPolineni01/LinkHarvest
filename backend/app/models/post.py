from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class SupplyDemandPost(Base):
    __tablename__ = "supply_demand_posts"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    post_type = Column(String, nullable=False)

    crop = Column(String, nullable=False)
    variety = Column(String, nullable=True)

    quantity = Column(Float, nullable=False)
    quality = Column(String, nullable=True)
    price = Column(Float, nullable=True)

    availability_date = Column(Date, nullable=True)
    required_date = Column(Date, nullable=True)

    location = Column(String, nullable=True)

    user = relationship("User", backref="posts")