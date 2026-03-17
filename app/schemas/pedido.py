from pydantic import BaseModel
from decimal import Decimal
from app.models.pedido import PedidoStatusEnum
from app.schemas.produto import ProdutoResponse


class CriarPedidoRequest(BaseModel):
    endereco_entrega: str


class ItemPedidoResponse(BaseModel):
    id: int
    produto_id: int
    quantidade: int
    preco_unitario: Decimal
    produto: ProdutoResponse

    model_config = {"from_attributes": True}


class PedidoResponse(BaseModel):
    id: int
    cliente_id: int
    status: PedidoStatusEnum
    total: Decimal
    endereco_entrega: str
    itens: list[ItemPedidoResponse]

    model_config = {"from_attributes": True}