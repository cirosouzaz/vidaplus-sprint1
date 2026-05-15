from fastapi import APIRouter
router = APIRouter()

@router.get('/')
def list_alerts():
    return [
        {"id": 1, "level": "atencao", "title": "Pressão arterial elevada", "is_read": False},
        {"id": 2, "level": "info", "title": "Consulta amanhã", "is_read": False},
    ]
