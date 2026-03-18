import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import create_app
from app.core.database import Base, get_db
from app.models import *  # garante que todos os models são carregados

# banco de dados em memória exclusivo para testes
# não toca no banco real de desenvolvimento
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


@pytest.fixture(scope="function")
def db():
    """
    Cria as tabelas antes de cada teste e as apaga depois.
    Garante que cada teste começa com um banco limpo.
    """
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """
    Cria um cliente HTTP de teste com o banco de testes injetado.
    Substitui o get_db real pelo get_db de teste.
    """
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app = create_app()
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def produto_payload():
    """Dados válidos para criar um produto nos testes."""
    return {
        "nome": "RTX 4070",
        "descricao": "Placa de vídeo gamer",
        "preco": 3500.00,
        "estoque": 10,
        "categoria": "GPU",
    }


@pytest.fixture
def usuario_admin_payload():
    """Dados válidos para criar um admin nos testes."""
    return {
        "nome": "Admin Teste",
        "email": "admin@teste.com",
        "senha": "senha123",
    }


@pytest.fixture
def usuario_cliente_payload():
    """Dados válidos para criar um cliente nos testes."""
    return {
        "nome": "Cliente Teste",
        "email": "cliente@teste.com",
        "senha": "senha123",
    }


def registrar_e_logar(client, payload):
    """
    Função auxiliar que registra e loga um usuário,
    retornando o token de acesso.
    """
    client.post("/api/v1/auth/register", json=payload)
    resposta = client.post("/api/v1/auth/login", json={
        "email": payload["email"],
        "senha": payload["senha"],
    })
    return resposta.json()["access_token"]


def promover_admin(db, email):
    """
    Função auxiliar que promove um usuário para admin diretamente no banco.
    """
    from app.models.cliente import Cliente, RoleEnum
    cliente = db.query(Cliente).filter(Cliente.email == email).first()
    cliente.role = RoleEnum.ADMIN
    db.commit()