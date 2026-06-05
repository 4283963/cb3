from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from app.core.database import Base


class WeightConfig(Base):
    __tablename__ = "weight_configs"

    id = Column(Integer, primary_key=True, index=True)
    metric_key = Column(String, unique=True, index=True)
    metric_name = Column(String)
    weight = Column(Float, default=1.0)
    description = Column(String, nullable=True)
    category = Column(String)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
