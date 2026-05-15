"""VidaPlus API — esqueleto funcional Sprint 1."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.endpoints import auth, appointments, medications, metrics, exams, alerts, ai_reports, users
from app.core.config import settings

app = FastAPI(
    title="VidaPlus API",
    description="Plataforma de gerenciamento de saúde pessoal — Sprint 1",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_PREFIX = "/api/v1"
app.include_router(auth.router, prefix=f"{API_PREFIX}/auth", tags=["Autenticação"])
app.include_router(users.router, prefix=f"{API_PREFIX}/users", tags=["Usuários"])
app.include_router(appointments.router, prefix=f"{API_PREFIX}/appointments", tags=["Consultas"])
app.include_router(medications.router, prefix=f"{API_PREFIX}/medications", tags=["Medicamentos"])
app.include_router(metrics.router, prefix=f"{API_PREFIX}/metrics", tags=["Métricas"])
app.include_router(exams.router, prefix=f"{API_PREFIX}/exams", tags=["Exames"])
app.include_router(alerts.router, prefix=f"{API_PREFIX}/alerts", tags=["Alertas"])
app.include_router(ai_reports.router, prefix=f"{API_PREFIX}/ai", tags=["Análise IA"])

@app.get("/health", tags=["Sistema"])
def health_check():
    return {"status": "ok", "project": "VidaPlus", "sprint": 1}
