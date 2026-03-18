import enum
from sqlalchemy import Integer, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import TimestampMixin


class CarrinhoStatusEnum(str, enum.Enum):
    ABERTO = "ABERTO"
    FINALIZADO = "FINALIZADO"
    ABANDONADO = "ABANDONADO"


class Carrinho(Base, TimestampMixin):
    __tablename__ = "carrinhos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    cliente_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("clientes.id"), nullable=False
    )
    status: Mapped[CarrinhoStatusEnum] = mapped_column(
        SAEnum(CarrinhoStatusEnum), default=CarrinhoStatusEnum.ABERTO, nullable=False
    )

    itens: Mapped[list["ItemCarrinho"]] = relationship(
        "ItemCarrinho", back_populates="carrinho"
    )


class ItemCarrinho(Base):
    __tablename__ = "itens_carrinho"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    carrinho_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("carrinhos.id"), nullable=False
    )
    produto_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("produtos.id"), nullable=False
    )
    quantidade: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    carrinho: Mapped["Carrinho"] = relationship("Carrinho", back_populates="itens")
    produto: Mapped["Produto"] = relationship("Produto")