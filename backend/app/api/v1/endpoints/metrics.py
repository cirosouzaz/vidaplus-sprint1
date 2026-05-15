from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

router = APIRouter()
metrics = []

class MetricCreate(BaseModel):
    type: str
    value: float
    value2: Optional[float] = None
    unit: str


def is_value_in_range(metric_type: str, value: float, value2: float | None = None) -> bool:
    ranges = {
        "peso": (2, 650),
        "glicemia": (20, 600),
        "frequencia_cardiaca": (20, 300),
        "saturacao_o2": (50, 100),
        "temperatura": (30.0, 45.0),
    }
    if metric_type == "pressao_arterial":
        return value2 is not None and 50 <= value <= 300 and 30 <= value2 <= 200
    lo, hi = ranges.get(metric_type, (0, 99999))
    return lo <= value <= hi

@router.get('/')
def list_metrics():
    return metrics

@router.post('/', status_code=201)
def create_metric(payload: MetricCreate):
    if not is_value_in_range(payload.type, payload.value, payload.value2):
        raise HTTPException(status_code=422, detail="Valor fora do intervalo aceitável")
    item = payload.model_dump()
    item['id'] = len(metrics) + 1
    metrics.append(item)
    return item
