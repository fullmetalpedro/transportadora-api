from fastapi import APIRouter

from app.controllers.cliente_controller import ClienteController
from app.routes.schemas import ClienteEntrada

router = APIRouter(prefix='/api/clientes', tags=['clientes'])
controller = ClienteController()


@router.get('')
def listar():
    return controller.listar()


@router.post('', status_code=201)
def criar(dados: ClienteEntrada):
    # 409 se o documento já existe, 422 se o nome ou o documento é inválido
    return controller.criar(dados.model_dump())
