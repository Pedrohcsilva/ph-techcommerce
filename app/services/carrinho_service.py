import logging
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.carrinho_repository import CarrinhoRepository
from app.repositories.produto_repository import ProdutoRepository
from app.schemas.carrinho import AdicionarItemRequest, AtualizarItemRequest
from app.models.carrinho import Carrinho

logger = logging.getLogger(__name__)


class CarrinhoService:

    def __init__(self, db: Session):
        self.carrinho_repo = CarrinhoRepository(db)
        self.produto_repo = ProdutoRepository(db)

    def _get_ou_criar_carrinho(self, cliente_id: int) -> Carrinho:
        carrinho = self.carrinho_repo.buscar_carrinho_aberto(cliente_id)
        if not carrinho:
            logger.info(f"Criando novo carrinho para cliente {cliente_id}")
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
        logger.info(f"Adicionando item — cliente_id={cliente_id} produto_id={dados.produto_id} quantidade={dados.quantidade}")

        try:
            # 1 — o produto existe?
            produto = self.produto_repo.buscar_por_id(dados.produto_id)
            if not produto:
                logger.warning(f"Produto {dados.produto_id} nao encontrado")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Produto não encontrado",
                )

            logger.info(f"Produto encontrado — nome={produto.nome} estoque={produto.estoque}")

            # 2 — tem estoque suficiente?
            if produto.estoque < dados.quantidade:
                logger.warning(f"Estoque insuficiente — disponivel={produto.estoque} solicitado={dados.quantidade}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Estoque insuficiente. Disponível: {produto.estoque}",
                )

            # 3 — busca ou cria o carrinho
            carrinho = self._get_ou_criar_carrinho(cliente_id)
            logger.info(f"Carrinho id={carrinho.id} status={carrinho.status}")

            # 4 — produto já está no carrinho? soma a quantidade
            item_existente = self.carrinho_repo.buscar_item(carrinho.id, dados.produto_id)
            if item_existente:
                nova_quantidade = item_existente.quantidade + dados.quantidade
                logger.info(f"Item ja existe no carrinho — quantidade_atual={item_existente.quantidade} nova={nova_quantidade}")
                if produto.estoque < nova_quantidade:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Estoque insuficiente. Disponível: {produto.estoque}",
                    )
                self.carrinho_repo.atualizar_quantidade(item_existente, nova_quantidade)
            else:
                logger.info(f"Adicionando novo item ao carrinho")
                self.carrinho_repo.adicionar_item(carrinho.id, dados.produto_id, dados.quantidade)

            carrinho_atualizado = self.carrinho_repo.buscar_carrinho_aberto(cliente_id)
            logger.info(f"Item adicionado com sucesso — carrinho_id={carrinho.id}")
            return carrinho_atualizado

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Erro inesperado ao adicionar item — erro={e}", exc_info=True)
            raise

    def atualizar_item(
        self, cliente_id: int, item_id: int, dados: AtualizarItemRequest
    ) -> Carrinho:
        logger.info(f"Atualizando item — cliente_id={cliente_id} item_id={item_id} quantidade={dados.quantidade}")
        try:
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

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Erro inesperado ao atualizar item — erro={e}", exc_info=True)
            raise

    def remover_item(self, cliente_id: int, item_id: int) -> Carrinho:
        logger.info(f"Removendo item — cliente_id={cliente_id} item_id={item_id}")
        try:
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

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Erro inesperado ao remover item — erro={e}", exc_info=True)
            raise