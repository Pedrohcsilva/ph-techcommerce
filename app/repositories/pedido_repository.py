from sqlalchemy.orm import Session, joinedload
from app.models.pedido import Pedido, ItemPedido, PedidoStatusEnum


class PedidoRepository:

    def __init__(self, db: Session):
        self.db = db

    def criar_pedido(
        self, cliente_id: int, total: float, endereco_entrega: str
    ) -> Pedido:
        pedido = Pedido(
            cliente_id=cliente_id,
            total=total,
            endereco_entrega=endereco_entrega,
        )
        self.db.add(pedido)
        self.db.flush()
        return pedido

    def adicionar_item(
        self, pedido_id: int, produto_id: int, quantidade: int, preco_unitario: float
    ) -> ItemPedido:
        item = ItemPedido(
            pedido_id=pedido_id,
            produto_id=produto_id,
            quantidade=quantidade,
            preco_unitario=preco_unitario,
        )
        self.db.add(item)
        return item

    def buscar_por_id(self, pedido_id: int, cliente_id: int) -> Pedido | None:
        return (
            self.db.query(Pedido)
            .options(
                joinedload(Pedido.itens).joinedload(ItemPedido.produto),
            )
            .filter(
                Pedido.id == pedido_id,
                Pedido.cliente_id == cliente_id,
            )
            .first()
        )

    def listar_por_cliente(self, cliente_id: int) -> list[Pedido]:
        return (
            self.db.query(Pedido)
            .options(
                joinedload(Pedido.itens).joinedload(ItemPedido.produto),
            )
            .filter(Pedido.cliente_id == cliente_id)
            .order_by(Pedido.data_criacao.desc())
            .all()
        )

    def atualizar_status(
        self, pedido: Pedido, status: PedidoStatusEnum
    ) -> Pedido:
        pedido.status = status
        self.db.commit()
        self.db.refresh(pedido)
        return pedido