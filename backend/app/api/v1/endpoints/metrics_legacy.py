"""Endpoints de métricas de saúde (UC-07)."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.models import MetricType, User
from app.schemas.metrics import MetricCreate, MetricResponse
from app.services.metric_service import MetricService

router = APIRouter()

# Intervalos de referência por tipo de métrica
REFERENCE_RANGES = {
    MetricType.BLOOD_PRESSURE: {"sys": (90, 140), "dia": (60, 90)},
    MetricType.WEIGHT:          {"min": 2, "max": 650},
    MetricType.GLUCOSE:         {"min": 70, "max": 180},
    MetricType.HEART_RATE:      {"min": 40, "max": 220},
    MetricType.OXYGEN_SAT:      {"min": 90, "max": 100},
    MetricType.TEMPERATURE:     {"min": 34.0, "max": 42.0},
}


@router.post("/", response_model=MetricResponse, status_code=201)
async def create_metric(
    payload:       MetricCreate,
    db:            AsyncSession = Depends(get_db),
    current_user:  User         = Depends(get_current_user),
):
    """Registra uma nova leitura de métrica de saúde."""
    service = MetricService(db)

    # Validação de faixa aceitável
    bounds = REFERENCE_RANGES.get(payload.type)
    if bounds:
        value = payload.value
        if payload.type == MetricType.BLOOD_PRESSURE:
            if not (90 <= value <= 300 and payload.value2 and 40 <= payload.value2 <= 200):
                raise HTTPException(422, detail="Valor fora do intervalo aceitável para pressão arterial.")
        else:
            lo, hi = bounds.get("min", 0), bounds.get("max", 9999)
            if not (lo <= value <= hi):
                raise HTTPException(422, detail="Valor fora do intervalo aceitável.")

    metric = await service.create(current_user.id, payload)

    # Verifica 3 leituras consecutivas fora do intervalo → gera alerta
    await service.check_consecutive_alerts(current_user, metric)

    return metric


@router.get("/", response_model=list[MetricResponse])
async def list_metrics(
    tipo:        Optional[MetricType] = Query(None),
    data_inicio: Optional[str]        = Query(None, description="YYYY-MM-DD"),
    data_fim:    Optional[str]        = Query(None, description="YYYY-MM-DD"),
    db:          AsyncSession          = Depends(get_db),
    current_user: User                = Depends(get_current_user),
):
    """Lista métricas do usuário com filtros opcionais."""
    service = MetricService(db)
    return await service.list_for_user(
        user_id=current_user.id,
        metric_type=tipo,
        start_date=data_inicio,
        end_date=data_fim,
    )


@router.get("/{metric_id}", response_model=MetricResponse)
async def get_metric(
    metric_id:   int,
    db:          AsyncSession = Depends(get_db),
    current_user: User        = Depends(get_current_user),
):
    service = MetricService(db)
    metric = await service.get_or_404(metric_id, current_user.id)
    return metric


@router.delete("/{metric_id}", status_code=204)
async def delete_metric(
    metric_id:   int,
    db:          AsyncSession = Depends(get_db),
    current_user: User        = Depends(get_current_user),
):
    service = MetricService(db)
    await service.get_or_404(metric_id, current_user.id)
    await service.delete(metric_id)
