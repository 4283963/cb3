from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class WeightConfigBase(BaseModel):
    metric_key: str
    metric_name: str
    weight: float
    description: Optional[str] = None
    category: str


class WeightConfigCreate(WeightConfigBase):
    pass


class WeightConfigUpdate(BaseModel):
    metric_name: Optional[str] = None
    weight: Optional[float] = None
    description: Optional[str] = None
    category: Optional[str] = None


class WeightConfig(WeightConfigBase):
    id: int
    updated_at: datetime

    class Config:
        from_attributes = True


class WeightConfigListResponse(BaseModel):
    data: List[WeightConfig]
    total: int


class WeightUpdateRequest(BaseModel):
    metric_key: str
    weight: float


class BatchWeightUpdateRequest(BaseModel):
    weights: List[WeightUpdateRequest]
