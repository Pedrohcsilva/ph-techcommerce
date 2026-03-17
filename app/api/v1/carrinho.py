from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user
from app.services.carrinho_service import CarrinhoService
from app.schemas.carrinho import (
    AdicionarItemRequest,
    AtualizarItemRequest,
    CarrinhoResponse,
)
from app.models.cliente import Cliente

router = APIRouter(prefix="/carrinho", tags=["Carrinho"])


def get_service(db: Session = Depends(get_db)) -> CarrinhoService:
    return CarrinhoService(db)


@router.get("/", response_model=CarrinhoResponse)
def ver_carrinho(
    current_user: Cliente = Depends(get_current_user),
    service: CarrinhoService = Depends(get_service),
):
    return service.buscar_carrinho(current_user.id)


@router.post("/itens", response_model=CarrinhoResponse, status_code=201)
def adicionar_item(
    dados: AdicionarItemRequest,
    current_user: Cliente = Depends(get_current_user),
    service: CarrinhoService = Depends(get_service),
):
    return service.adicionar_item(current_user.id, dados)


@router.put("/itens/{item_id}", response_model=CarrinhoResponse)
def atualizar_item(
    item_id: int,
    dados: AtualizarItemRequest,
    current_user: Cliente = Depends(get_current_user),
    service: CarrinhoService = Depends(get_service),
):
    return service.atualizar_item(current_user.id, item_id, dados)


@router.delete("/itens/{item_id}", status_code=204)
def remover_item(
    item_id: int,
    current_user: Cliente = Depends(get_current_user),
    service: CarrinhoService = Depends(get_service),
):
    service.remover_item(current_user.id, item_id)