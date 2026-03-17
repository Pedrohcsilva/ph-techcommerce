from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.auth_service import AuthService
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, RefreshRequest
from app.schemas.cliente import ClienteResponse
from app.core.deps import get_current_user
from app.models.cliente import Cliente

router = APIRouter(prefix="/auth", tags=["Autenticação"])


def get_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(db)


@router.post("/register", response_model=TokenResponse, status_code=201)
def registrar(dados: RegisterRequest, service: AuthService = Depends(get_service)):
    return service.registrar(dados)


@router.post("/login", response_model=TokenResponse)
def login(dados: LoginRequest, service: AuthService = Depends(get_service)):
    return service.login(dados)


@router.post("/refresh", response_model=TokenResponse)
def renovar_token(dados: RefreshRequest, service: AuthService = Depends(get_service)):
    return service.renovar_token(dados)


@router.get("/me", response_model=ClienteResponse)
def meu_perfil(current_user: Cliente = Depends(get_current_user)):
    return current_user