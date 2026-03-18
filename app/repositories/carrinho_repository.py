from sqlalchemy.orm import Session, joinedload
from app.models.carrinho import Carrinho, ItemCarrinho, CarrinhoStatusEnum


class CarrinhoRepository:

    def __init__(self, db: Session):
        self.db = db

    def buscar_carrinho_aberto(self, cliente_id: int) -> Carrinho | None:
        return (
            self.db.query(Carrinho)
            .options(
                joinedload(Carrinho.itens).joinedload(ItemCarrinho.produto),
            )
            .filter(
                Carrinho.cliente_id == cliente_id,
                Carrinho.status == CarrinhoStatusEnum.ABERTO,
            )
            .first()
        )

    def criar_carrinho(self, cliente_id: int) -> Carrinho:
        carrinho = Carrinho(cliente_id=cliente_id)
        self.db.add(carrinho)
        self.db.commit()
        self.db.refresh(carrinho)
        return carrinho

    def buscar_item(self, carrinho_id: int, produto_id: int) -> ItemCarrinho | None:
        return (
            self.db.query(ItemCarrinho)
            .filter(
                ItemCarrinho.carrinho_id == carrinho_id,
                ItemCarrinho.produto_id == produto_id,
            )
            .first()
        )

    def buscar_item_por_id(self, item_id: int) -> ItemCarrinho | None:
        return (
            self.db.query(ItemCarrinho)
            .filter(ItemCarrinho.id == item_id)
            .first()
        )

    def adicionar_item(
        self, carrinho_id: int, produto_id: int, quantidade: int
    ) -> ItemCarrinho:
        item = ItemCarrinho(
            carrinho_id=carrinho_id,
            produto_id=produto_id,
            quantidade=quantidade,
        )
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def atualizar_quantidade(
        self, item: ItemCarrinho, quantidade: int
    ) -> ItemCarrinho:
        item.quantidade = quantidade
        self.db.commit()
        self.db.refresh(item)
        return item

    def remover_item(self, item: ItemCarrinho) -> None:
        self.db.delete(item)
        self.db.commit()

    def fechar_carrinho(self, carrinho: Carrinho) -> Carrinho:
        carrinho.status = CarrinhoStatusEnum.FINALIZADO
        self.db.commit()
        return carrinho