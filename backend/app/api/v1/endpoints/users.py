from fastapi import APIRouter
router = APIRouter()

@router.get('/me')
def me():
    return {"id": 1, "full_name": "Usuário Demo", "email": "demo@vidaplus.local"}

@router.get('/profile')
def profile():
    return {"height_cm": 175, "blood_type": "O+", "allergies": []}
