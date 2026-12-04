from app.data.repositorio import PASTA_DADOS, RepositorioJson
from app.models.cliente import Cliente
from app.models.excecoes import ConflitoError, NaoEncontradoError


class ClienteController:
    """Casos de uso de cliente: chama a model e o repositório. Não conhece HTTP."""

    def __init__(self, repositorio=None):
        if repositorio is None:
            repositorio = RepositorioJson(PASTA_DADOS / 'clientes.json')
        self._repo = repositorio

    def _todos(self):
        return [Cliente.de_dicionario(d) for d in self._repo.listar()]

    def buscar_objeto(self, id):
        """Usado pelo FreteController para montar a composição."""
        dados = self._repo.buscar(id)
        if dados is None:
            raise NaoEncontradoError(f'cliente {id} não encontrado')
        return Cliente.de_dicionario(dados)

    def listar(self):
        return [c.para_dicionario() for c in self._todos()]

    def criar(self, dados):
        novo = Cliente(None, dados.get('nome'), dados.get('documento'))  # a model valida
        if any(c.tem_documento(novo.documento) for c in self._todos()):
            raise ConflitoError(f'já existe cliente com o documento {novo.documento}')
        return self._repo.inserir(novo.para_dicionario())
