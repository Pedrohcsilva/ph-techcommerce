from sqlalchemy.orm import Session
from app.models.cliente import Cliente
from app.schemas.auth import RegisterRequest
from app.core.security import hash_senha


class ClienteRepository:

    def __init__(self, db: Session):
        self.db = db

    def buscar_por_email(self, email: str) -> Cliente | None:
        return self.db.query(Cliente).filter(Cliente.email == email).first()

    def buscar_por_id(self, cliente_id: int) -> Cliente | None:
        return (
            self.db.query(Cliente)
            .filter(Cliente.id == cliente_id, Cliente.ativo == True)
            .first()
        )

    def criar(self, dados: RegisterRequest) -> Cliente:
        cliente = Cliente(
            nome=dados.nome,
            email=dados.email,
            senha_hash=hash_senha(dados.senha),
        )
        self.db.add(cliente)
        self.db.commit()
        self.db.refresh(cliente)
        return cliente