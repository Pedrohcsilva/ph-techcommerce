from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user, get_admin_user
from app.models.cliente import Cliente
from app.services.produto_service import ProdutoService
from app.schemas.produto import ProdutoCreate, ProdutoUpdate, ProdutoResponse

router = APIRouter(prefix="/produtos", tags=["Produtos"])


def get_service(db: Session = Depends(get_db)) -> ProdutoService:
    return ProdutoService(db)


@router.get("/", response_model=list[ProdutoResponse])
def listar_produtos(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    service: ProdutoService = Depends(get_service),
):
    return service.listar_produtos(skip=skip, limit=limit)


@router.get("/{produto_id}", response_model=ProdutoResponse)
def buscar_produto(
    produto_id: int,
    service: ProdutoService = Depends(get_service),
):
    return service.buscar_produto(produto_id)


@router.post("/", response_model=ProdutoResponse, status_code=201)
def criar_produto(
    dados: ProdutoCreate,
    service: ProdutoService = Depends(get_service),
    _: Cliente = Depends(get_admin_user),  # esta linha precisa estar aqui
):
    return service.criar_produto(dados)


@router.put("/{produto_id}", response_model=ProdutoResponse)
def atualizar_produto(
    produto_id: int,
    dados: ProdutoUpdate,
    service: ProdutoService = Depends(get_service),
):
    return service.atualizar_produto(produto_id, dados)


@router.delete("/{produto_id}", response_model=ProdutoResponse)
def deletar_produto(
    produto_id: int,
    service: ProdutoService = Depends(get_service),
):
    return service.deletar_produto(produto_id)