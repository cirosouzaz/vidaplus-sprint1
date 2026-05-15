"""VidaPlus API — ponto de entrada FastAPI."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.endpoints import (
    auth, users, appointments, medications,
    metrics, exams, alerts, ai_reports,
)
from app.core.config import settings
from app.db.session import engine
from app.models.models import Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: criar tabelas (em produção, use Alembic)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown: fechar conexões
    await engine.dispose()


app = FastAPI(
    title="VidaPlus API",
    description="Plataforma de Gerenciamento de Saúde Pessoal",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rotas
API_PREFIX = "/api/v1"
app.include_router(auth.router,         prefix=f"{API_PREFIX}/auth",         tags=["Autenticação"])
app.include_router(users.router,        prefix=f"{API_PREFIX}/users",        tags=["Usuários"])
app.include_router(appointments.router, prefix=f"{API_PREFIX}/appointments", tags=["Consultas"])
app.include_router(medications.router,  prefix=f"{API_PREFIX}/medications",  tags=["Medicamentos"])
app.include_router(metrics.router,      prefix=f"{API_PREFIX}/metrics",      tags=["Métricas"])
app.include_router(exams.router,        prefix=f"{API_PREFIX}/exams",        tags=["Exames"])
app.include_router(alerts.router,       prefix=f"{API_PREFIX}/alerts",       tags=["Alertas"])
app.include_router(ai_reports.router,   prefix=f"{API_PREFIX}/ai",           tags=["Análise IA"])


@app.get("/health", tags=["Sistema"])
async def health_check():
    return {"status": "ok", "version": "1.0.0"}
