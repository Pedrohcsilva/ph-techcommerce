from pydantic import BaseModel, EmailStr
from app.models.cliente import RoleEnum


class ClienteResponse(BaseModel):
    id: int
    nome: str
    email: EmailStr
    role: RoleEnum
    ativo: bool

    model_config = {"from_attributes": True}