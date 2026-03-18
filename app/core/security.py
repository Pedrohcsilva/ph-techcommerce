from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
import bcrypt
from app.core.config import settings

pwd_context_schemes = ["bcrypt"]


def hash_senha(senha: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(senha.encode("utf-8"), salt).decode("utf-8")


def verificar_senha(senha: str, senha_hash: str) -> bool:
    return bcrypt.checkpw(senha.encode("utf-8"), senha_hash.encode("utf-8"))


def criar_access_token(data: dict) -> str:
    dados = data.copy()
    expiracao = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    dados.update({"exp": expiracao, "type": "access"})
    return jwt.encode(dados, settings.secret_key, algorithm=settings.algorithm)


def criar_refresh_token(data: dict) -> str:
    dados = data.copy()
    expiracao = datetime.now(timezone.utc) + timedelta(
        days=settings.refresh_token_expire_days
    )
    dados.update({"exp": expiracao, "type": "refresh"})
    return jwt.encode(dados, settings.secret_key, algorithm=settings.algorithm)


def decodificar_token(token: str) -> dict:
    try:
        return jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
    except JWTError:
        return None