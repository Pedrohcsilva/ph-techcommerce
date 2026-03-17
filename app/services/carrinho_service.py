from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.carrinho_repository import CarrinhoRepository
from app.repositories.produto_repository import ProdutoRepository
from app.schemas.carrinho import AdicionarItemRequest, AtualizarItemRequest
from app.models.carrinho import Carrinho


class CarrinhoService:

    def __init__(self, db: Session):
        self.carrinho_repo = CarrinhoRepository(db)
        self.produto_repo = ProdutoRepository(db)

    def _get_ou_criar_carrinho(self, cliente_id: int) -> Carrinho:
        carrinho = self.carrinho_repo.buscar_carrinho_aberto(cliente_id)
        if not carrinho:
            carrinho = self.carrinho_repo.criar_carrinho(cliente_id)
        return carrinho

    def buscar_carrinho(self, cliente_id: int) -> Carrinho:
        carrinho = self.carrinho_repo.buscar_carrinho_aberto(cliente_id)
        if not carrinho:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Nenhum carrinho aberto encontrado",
            )
        return carrinho

    def adicionar_item(
        self, cliente_id: int, dados: AdicionarItemRequest
    ) -> Carrinho:
        # 1 — o produto existe?
        produto = self.produto_repo.buscar_por_id(dados.produto_id)
        if not produto:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Produto não encontrado",
            )

        # 2 — tem estoque suficiente?
        if produto.estoque < dados.quantidade:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Estoque insuficiente. Disponível: {produto.estoque}",
            )

        # 3 — busca ou cria o carrinho
        carrinho = self._get_ou_criar_carrinho(cliente_id)

        # 4 — produto já está no carrinho? soma a quantidade
        item_existente = self.carrinho_repo.buscar_item(carrinho.id, dados.produto_id)
        if item_existente:
            nova_quantidade = item_existente.quantidade + dados.quantidade
            if produto.estoque < nova_quantidade:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Estoque insuficiente. Disponível: {produto.estoque}",
                )
            self.carrinho_repo.atualizar_quantidade(item_existente, nova_quantidade)
        else:
            self.carrinho_repo.adicionar_item(carrinho.id, dados.produto_id, dados.quantidade)

        return self.carrinho_repo.buscar_carrinho_aberto(cliente_id)

    def atualizar_item(
        self, cliente_id: int, item_id: int, dados: AtualizarItemRequest
    ) -> Carrinho:
        carrinho = self.buscar_carrinho(cliente_id)

        item = self.carrinho_repo.buscar_item_por_id(item_id)
        if not item or item.carrinho_id != carrinho.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item não encontrado no carrinho",
            )

        produto = self.produto_repo.buscar_por_id(item.produto_id)
        if produto.estoque < dados.quantidade:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Estoque insuficiente. Disponível: {produto.estoque}",
            )

        self.carrinho_repo.atualizar_quantidade(item, dados.quantidade)
        return self.carrinho_repo.buscar_carrinho_aberto(cliente_id)

    def remover_item(self, cliente_id: int, item_id: int) -> Carrinho:
        carrinho = self.buscar_carrinho(cliente_id)

        item = self.carrinho_repo.buscar_item_por_id(item_id)
        if not item or item.carrinho_id != carrinho.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item não encontrado no carrinho",
            )

        self.carrinho_repo.remover_item(item)
        carrinho = self.carrinho_repo.buscar_carrinho_aberto(cliente_id)
        if carrinho is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Carrinho não encontrado após remoção",
            )
        return carrinho