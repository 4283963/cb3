from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.weight_config import WeightConfig
from app.schemas.weight import (
    WeightConfig as WeightConfigSchema,
    WeightConfigCreate,
    BatchWeightUpdateRequest,
    WeightConfigListResponse
)

router = APIRouter()

DEFAULT_WEIGHTS = [
    {"metric_key": "lines_added", "metric_name": "新增代码行数", "weight": 0.1, "category": "code", "description": "每新增一行代码得分"},
    {"metric_key": "lines_deleted", "metric_name": "删除代码行数", "weight": 0.05, "category": "code", "description": "每删除一行代码得分"},
    {"metric_key": "commit_count", "metric_name": "提交次数", "weight": 2.0, "category": "code", "description": "每次提交得分"},
    {"metric_key": "bug_resolved", "metric_name": "解决 Bug 数", "weight": 5.0, "category": "quality", "description": "每解决一个 Bug 得分"},
    {"metric_key": "bug_introduced_penalty", "metric_name": "引入 Bug 惩罚", "weight": -3.0, "category": "quality", "description": "每引入一个 Bug 扣分"},
    {"metric_key": "story_points", "metric_name": "完成故事点", "weight": 3.0, "category": "task", "description": "每完成一个故事点得分"},
]


def init_default_weights(db: Session):
    for w in DEFAULT_WEIGHTS:
        existing = db.query(WeightConfig).filter(WeightConfig.metric_key == w["metric_key"]).first()
        if not existing:
            db_weight = WeightConfig(**w)
            db.add(db_weight)
    db.commit()


@router.get("", response_model=WeightConfigListResponse)
def get_weights(db: Session = Depends(get_db)):
    init_default_weights(db)
    weights = db.query(WeightConfig).all()
    return WeightConfigListResponse(data=weights, total=len(weights))


@router.post("/batch")
def update_weights_batch(
    request: BatchWeightUpdateRequest,
    db: Session = Depends(get_db)
):
    for item in request.weights:
        weight_config = db.query(WeightConfig).filter(
            WeightConfig.metric_key == item.metric_key
        ).first()
        
        if not weight_config:
            raise HTTPException(status_code=404, detail=f"Metric {item.metric_key} not found")
        
        weight_config.weight = item.weight
    
    db.commit()
    return {"status": "success", "updated_count": len(request.weights)}


@router.put("/{metric_key}", response_model=WeightConfigSchema)
def update_weight(
    metric_key: str,
    weight: float,
    db: Session = Depends(get_db)
):
    weight_config = db.query(WeightConfig).filter(
        WeightConfig.metric_key == metric_key
    ).first()
    
    if not weight_config:
        raise HTTPException(status_code=404, detail="Weight config not found")
    
    weight_config.weight = weight
    db.commit()
    db.refresh(weight_config)
    return weight_config


@router.post("/reset")
def reset_weights(db: Session = Depends(get_db)):
    for w in DEFAULT_WEIGHTS:
        weight_config = db.query(WeightConfig).filter(
            WeightConfig.metric_key == w["metric_key"]
        ).first()
        if weight_config:
            weight_config.weight = w["weight"]
    
    db.commit()
    return {"status": "success", "message": "所有权重已重置为默认值"}
