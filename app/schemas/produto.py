from pydantic import BaseModel, Field
from decimal import Decimal
from app.models.produto import CategoriaEnum


class ProdutoCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=200)
    descricao: str | None = None
    preco: Decimal = Field(gt=0, decimal_places=2)
    estoque: int = Field(ge=0)
    categoria: CategoriaEnum


class ProdutoUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=2, max_length=200)
    descricao: str | None = None
    preco: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    estoque: int | None = Field(default=None, ge=0)
    categoria: CategoriaEnum | None = None


class ProdutoResponse(BaseModel):
    id: int
    nome: str
    descricao: str | None
    preco: Decimal
    estoque: int
    categoria: CategoriaEnum
    ativo: bool

    model_config = {"from_attributes": True}