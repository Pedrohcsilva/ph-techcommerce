from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.cliente_repository import ClienteRepository
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, RefreshRequest
from app.core.security import verificar_senha, criar_access_token, criar_refresh_token, decodificar_token


class AuthService:

    def __init__(self, db: Session):
        self.repository = ClienteRepository(db)

    def registrar(self, dados: RegisterRequest) -> TokenResponse:
        if self.repository.buscar_por_email(dados.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email já cadastrado",
            )
        cliente = self.repository.criar(dados)
        return self._gerar_tokens(cliente.id)

    def login(self, dados: LoginRequest) -> TokenResponse:
        cliente = self.repository.buscar_por_email(dados.email)
        if not cliente or not verificar_senha(dados.senha, cliente.senha_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email ou senha incorretos",
            )
        return self._gerar_tokens(cliente.id)

    def renovar_token(self, dados: RefreshRequest) -> TokenResponse:
        payload = decodificar_token(dados.refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token inválido",
            )
        return self._gerar_tokens(int(payload.get("sub")))

    def _gerar_tokens(self, cliente_id: int) -> TokenResponse:
        access = criar_access_token({"sub": str(cliente_id)})
        refresh = criar_refresh_token({"sub": str(cliente_id)})
        return TokenResponse(access_token=access, refresh_token=refresh)