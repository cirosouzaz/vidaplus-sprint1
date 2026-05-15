from fastapi import APIRouter
from app.core.config import settings

router = APIRouter()

@router.post('/analysis')
def generate_analysis(payload: dict):
    """Identifica a integração OpenAI prevista para análise personalizada."""
    return {
        "external_api": "OpenAI",
        "model": "gpt-4o/gpt-4o-mini",
        "configured": bool(settings.openai_api_key),
        "justification": "Gerar resumo de tendências, pontos de atenção e recomendações gerais de bem-estar com base nos registros do usuário.",
        "demo_result": "Análise IA simulada para o esqueleto funcional da Sprint 1. Não substitui orientação médica.",
    }
