from typing import Optional

from fastapi import APIRouter, Response

from app.controllers.frete_controller import FreteController
from app.routes.schemas import CotacaoEntrada, FreteAlteracao, FreteEntrada

router = APIRouter(prefix='/api', tags=['fretes'])
controller = FreteController()

# Nenhuma regra aqui. Os erros (404, 409, 422) são traduzidos em erros_http.py.


@router.get('/fretes')
def listar(tipo: Optional[str] = None):
    return controller.listar(tipo)


@router.get('/fretes/{id}')
def buscar(id: int):
    return controller.buscar(id)


@router.post('/fretes', status_code=201)
def criar(dados: FreteEntrada):
    return controller.criar(dados.model_dump())


@router.patch('/fretes/{id}')
def alterar(id: int, dados: FreteAlteracao):
    return controller.alterar(id, dados.model_dump())


@router.delete('/fretes/{id}', status_code=204)
def remover(id: int):
    controller.remover(id)
    return Response(status_code=204)


@router.get('/fretes/{id}/cotacao')
def cotacao(id: int):
    return controller.cotacao(id)


@router.post('/cotacao')
def simular_cotacao(dados: CotacaoEntrada):
    return controller.simular(dados.model_dump())
