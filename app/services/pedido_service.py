from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.pedido_repository import PedidoRepository
from app.repositories.carrinho_repository import CarrinhoRepository
from app.repositories.produto_repository import ProdutoRepository
from app.schemas.pedido import CriarPedidoRequest
from app.worker.rabbitmq import publicar_evento


class PedidoService:

    def __init__(self, db: Session):
        self.db = db
        self.pedido_repo = PedidoRepository(db)
        self.carrinho_repo = CarrinhoRepository(db)
        self.produto_repo = ProdutoRepository(db)

    def finalizar_pedido(self, cliente_id: int, dados: CriarPedidoRequest):
        # 1 — verifica se o cliente tem carrinho aberto com itens
        carrinho = self.carrinho_repo.buscar_carrinho_aberto(cliente_id)
        if not carrinho or not carrinho.itens:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Carrinho vazio ou inexistente",
            )

        # 2 — valida estoque de todos os itens ANTES de começar
        for item in carrinho.itens:
            produto = self.produto_repo.buscar_por_id(item.produto_id)
            if not produto or produto.estoque < item.quantidade:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Estoque insuficiente para o produto {item.produto_id}",
                )

        try:
            # 3 — calcula o total
            total = sum(
                item.produto.preco * item.quantidade
                for item in carrinho.itens
            )

            # 4 — cria o pedido
            pedido = self.pedido_repo.criar_pedido(
                cliente_id=cliente_id,
                total=float(total),
                endereco_entrega=dados.endereco_entrega,
            )

            # 5 — cria os itens e deduz estoque
            for item in carrinho.itens:
                produto = self.produto_repo.buscar_por_id(item.produto_id)
                self.pedido_repo.adicionar_item(
                    pedido_id=pedido.id,
                    produto_id=item.produto_id,
                    quantidade=item.quantidade,
                    preco_unitario=float(produto.preco),
                )
                produto.estoque -= item.quantidade

            # 6 — fecha o carrinho
            self.carrinho_repo.fechar_carrinho(carrinho)

            # 7 — confirma tudo de uma vez
            self.db.commit()

            # 8 — busca o pedido completo com joinedload
            pedido_completo = self.pedido_repo.buscar_por_id(pedido.id, cliente_id)

            # 9 — publica o evento APÓS o commit
            publicar_evento("pedido_criado", {
                "pedido_id": pedido.id,
                "cliente_id": cliente_id,
                "total": float(total),
            })

            return pedido_completo

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Erro ao processar pedido",
            )

    def buscar_pedido(self, pedido_id: int, cliente_id: int):
        pedido = self.pedido_repo.buscar_por_id(pedido_id, cliente_id)
        if not pedido:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pedido não encontrado",
            )
        return pedido

    def listar_pedidos(self, cliente_id: int):
        return self.pedido_repo.listar_por_cliente(cliente_id)

    def cancelar_pedido(self, pedido_id: int, cliente_id: int):
        from app.models.pedido import PedidoStatusEnum

        pedido = self.buscar_pedido(pedido_id, cliente_id)

        if pedido.status != PedidoStatusEnum.PENDENTE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Apenas pedidos pendentes podem ser cancelados",
            )

        for item in pedido.itens:
            produto = self.produto_repo.buscar_por_id(item.produto_id)
            if produto:
                produto.estoque += item.quantidade

        return self.pedido_repo.atualizar_status(
            pedido, PedidoStatusEnum.CANCELADO
        )