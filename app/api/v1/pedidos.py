from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user
from app.services.pedido_service import PedidoService
from app.schemas.pedido import CriarPedidoRequest, PedidoResponse
from app.models.cliente import Cliente

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


def get_service(db: Session = Depends(get_db)) -> PedidoService:
    return PedidoService(db)


@router.post("/", response_model=PedidoResponse, status_code=201)
def finalizar_pedido(
    dados: CriarPedidoRequest,
    current_user: Cliente = Depends(get_current_user),
    service: PedidoService = Depends(get_service),
):
    return service.finalizar_pedido(current_user.id, dados)


@router.get("/", response_model=list[PedidoResponse])
def listar_pedidos(
    current_user: Cliente = Depends(get_current_user),
    service: PedidoService = Depends(get_service),
):
    return service.listar_pedidos(current_user.id)


@router.get("/{pedido_id}", response_model=PedidoResponse)
def buscar_pedido(
    pedido_id: int,
    current_user: Cliente = Depends(get_current_user),
    service: PedidoService = Depends(get_service),
):
    return service.buscar_pedido(pedido_id, current_user.id)


@router.patch("/{pedido_id}/cancelar", response_model=PedidoResponse)
def cancelar_pedido(
    pedido_id: int,
    current_user: Cliente = Depends(get_current_user),
    service: PedidoService = Depends(get_service),
):
    return service.cancelar_pedido(pedido_id, current_user.id)