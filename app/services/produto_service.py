from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.produto_repository import ProdutoRepository
from app.schemas.produto import ProdutoCreate, ProdutoUpdate


class ProdutoService:

    def __init__(self, db: Session):
        self.repository = ProdutoRepository(db)

    def listar_produtos(self, skip: int = 0, limit: int = 20):
        return self.repository.listar(skip=skip, limit=limit)

    def buscar_produto(self, produto_id: int):
        produto = self.repository.buscar_por_id(produto_id)
        if not produto:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Produto {produto_id} não encontrado",
            )
        return produto

    def criar_produto(self, dados: ProdutoCreate):
        return self.repository.criar(dados)

    def atualizar_produto(self, produto_id: int, dados: ProdutoUpdate):
        produto = self.buscar_produto(produto_id)
        return self.repository.atualizar(produto, dados)

    def deletar_produto(self, produto_id: int):
        produto = self.buscar_produto(produto_id)
        return self.repository.deletar(produto)