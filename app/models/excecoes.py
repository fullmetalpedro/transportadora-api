"""Erros de negócio do sistema.

A model só diz O QUE deu errado. Quem decide o código HTTP de cada erro
é a camada de rotas (app/routes/erros_http.py). Por isso nenhuma destas
classes conhece a web ou números de status.
"""


class ErroNegocio(Exception):
    """Base de todos os erros de regra de negócio."""


class NaoEncontradoError(ErroNegocio):
    """O registro pedido não existe. Vira 404."""


class ConflitoError(ErroNegocio):
    """O pedido bate de frente com algo que já existe. Vira 409."""


class DadoInvalidoError(ErroNegocio):
    """O dado chegou no formato certo, mas quebra uma regra. Vira 422."""
