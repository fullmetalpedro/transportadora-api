"""Tradução dos erros de negócio para código HTTP.

Só a camada de rotas conhece números como 404. As models levantam
NaoEncontradoError, ConflitoError ou DadoInvalidoError e o FastAPI
chama o tratador abaixo, que escolhe o código pela tabela.
"""
from fastapi import Request
from fastapi.responses import JSONResponse

from app.models.excecoes import (ConflitoError, DadoInvalidoError, ErroNegocio,
                                 NaoEncontradoError)

STATUS_HTTP = {
    NaoEncontradoError: 404,
    ConflitoError: 409,
    DadoInvalidoError: 422,
}


async def tratar_erro_negocio(request: Request, erro: ErroNegocio):
    status = STATUS_HTTP.get(type(erro), 400)
    return JSONResponse(status_code=status, content={'detail': str(erro)})


def registrar_tratadores(app):
    # vale para ErroNegocio e todas as filhas: nenhuma regra termina em 500
    app.add_exception_handler(ErroNegocio, tratar_erro_negocio)
