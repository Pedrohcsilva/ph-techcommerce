from sqlalchemy.orm import Session
from app.models.produto import Produto
from app.schemas.produto import ProdutoCreate, ProdutoUpdate


class ProdutoRepository:

    def __init__(self, db: Session):
        self.db = db

    def listar(self, skip: int = 0, limit: int = 20) -> list[Produto]:
        return (
            self.db.query(Produto)
            .filter(Produto.ativo == True)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def buscar_por_id(self, produto_id: int) -> Produto | None:
        return (
            self.db.query(Produto)
            .filter(Produto.id == produto_id, Produto.ativo == True)
            .first()
        )

    def criar(self, dados: ProdutoCreate) -> Produto:
        produto = Produto(**dados.model_dump())
        self.db.add(produto)
        self.db.commit()
        self.db.refresh(produto)
        return produto

    def atualizar(self, produto: Produto, dados: ProdutoUpdate) -> Produto:
        for campo, valor in dados.model_dump(exclude_unset=True).items():
            setattr(produto, campo, valor)
        self.db.commit()
        self.db.refresh(produto)
        return produto

    def deletar(self, produto: Produto) -> Produto:
        produto.ativo = False
        self.db.commit()
        return produto  