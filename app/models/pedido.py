import enum
from sqlalchemy import Integer, Numeric, String, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import TimestampMixin


class PedidoStatusEnum(str, enum.Enum):
    PENDENTE = "PENDENTE"
    PROCESSANDO = "PROCESSANDO"
    CONCLUIDO = "CONCLUIDO"
    CANCELADO = "CANCELADO"


class Pedido(Base, TimestampMixin):
    __tablename__ = "pedidos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    cliente_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("clientes.id"), nullable=False
    )
    status: Mapped[PedidoStatusEnum] = mapped_column(
        SAEnum(PedidoStatusEnum), default=PedidoStatusEnum.PENDENTE, nullable=False
    )
    total: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    endereco_entrega: Mapped[str] = mapped_column(String(300), nullable=False)

    itens: Mapped[list["ItemPedido"]] = relationship(
        "ItemPedido", back_populates="pedido"
    )


class ItemPedido(Base):
    __tablename__ = "itens_pedido"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pedido_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("pedidos.id"), nullable=False
    )
    produto_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("produtos.id"), nullable=False
    )
    quantidade: Mapped[int] = mapped_column(Integer, nullable=False)
    preco_unitario: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)

    pedido: Mapped["Pedido"] = relationship("Pedido", back_populates="itens")
    produto: Mapped["Produto"] = relationship("Produto")