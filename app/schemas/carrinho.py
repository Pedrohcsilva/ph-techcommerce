from pydantic import BaseModel, Field
from app.schemas.produto import ProdutoResponse


class AdicionarItemRequest(BaseModel):
    produto_id: int
    quantidade: int = Field(gt=0)


class AtualizarItemRequest(BaseModel):
    quantidade: int = Field(gt=0)


class ItemCarrinhoResponse(BaseModel):
    id: int
    produto_id: int
    quantidade: int
    produto: ProdutoResponse

    model_config = {"from_attributes": True}


class CarrinhoResponse(BaseModel):
    id: int
    cliente_id: int
    status: str
    itens: list[ItemCarrinhoResponse]

    model_config = {"from_attributes": True}