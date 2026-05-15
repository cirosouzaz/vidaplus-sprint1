from fastapi import APIRouter
from pydantic import BaseModel, EmailStr

router = APIRouter()

class RegisterRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str

@router.post('/register', status_code=201)
def register(payload: RegisterRequest):
    return {"message": "cadastro recebido", "email": payload.email, "status": "pendente_verificacao"}

@router.post('/login')
def login():
    return {"access_token": "sprint1-demo-token", "token_type": "bearer"}

@router.get('/google')
def google_oauth_identified():
    return {"provider": "Google OAuth2", "status": "integração identificada para Sprint 1"}
