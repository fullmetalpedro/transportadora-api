from app.controllers.cliente_controller import ClienteController
from app.data.repositorio import PASTA_DADOS, RepositorioJson
from app.models.carga import criar_carga
from app.models.excecoes import NaoEncontradoError
from app.models.frete import Frete


class FreteController:
    """Casos de uso de frete.

    Repare: o controller nunca pergunta de que classe é a carga.
    Ele chama carga.custo(km) e cada filha responde do seu jeito.
    """

    def __init__(self, repositorio=None, clientes=None):
        if repositorio is None:
            repositorio = RepositorioJson(PASTA_DADOS / 'fretes.json')
        if clientes is None:
            clientes = ClienteController()
        self._repo = repositorio
        self._clientes = clientes

    # --- do dicionário do JSON para os objetos (composição) ---
    def _montar(self, dados):
        cliente = self._clientes.buscar_objeto(dados['cliente_id'])
        carga = criar_carga(dados['carga'])
        return Frete(dados['id'], carga, cliente, dados['distancia_km'])

    def _buscar_objeto(self, id):
        dados = self._repo.buscar(id)
        if dados is None:
            raise NaoEncontradoError(f'frete {id} não encontrado')
        return self._montar(dados)

    # --- dos objetos para a resposta ---
    def _para_resposta(self, frete):
        return {
            'id': frete.id,
            'cliente': {'id': frete.cliente.id, 'nome': frete.cliente.nome},
            'distancia_km': frete.distancia_km,
            'carga': frete.carga.para_dicionario(),
            'valor_total': frete.valor_total(),
        }

    def _detalhar(self, carga, km):
        base = carga.custo_base(km)
        total = carga.custo(km)  # a mesma chamada para qualquer filha
        return {
            'tipo_carga': carga.tipo,
            'distancia_km': km,
            'peso_kg': carga.peso_kg,
            'custo_base': base,
            'adicional': round(total - base, 2),
            'motivo_adicional': carga.DESCRICAO_ADICIONAL,
            'total': total,
        }

    # --- casos de uso ---
    def listar(self, tipo=None):
        fretes = [self._montar(d) for d in self._repo.listar()]
        if tipo:
            fretes = [f for f in fretes if f.e_do_tipo(tipo)]
        return [self._para_resposta(f) for f in fretes]

    def buscar(self, id):
        return self._para_resposta(self._buscar_objeto(id))

    def criar(self, dados):
        cliente = self._clientes.buscar_objeto(dados.get('cliente_id'))   # 404 se não existe
        carga = criar_carga(dados.get('carga') or {})                     # 422 se quebra regra
        frete = Frete(None, carga, cliente, dados.get('distancia_km'))    # 422 se km <= 0
        salvo = self._repo.inserir(frete.para_dicionario())
        return self._para_resposta(self._montar(salvo))

    def alterar(self, id, dados):
        frete = self._buscar_objeto(id)
        # cada atribuição passa pelo setter da model, que valida a regra
        if dados.get('distancia_km') is not None:
            frete.distancia_km = dados['distancia_km']
        if dados.get('descricao') is not None:
            frete.carga.descricao = dados['descricao']
        if dados.get('peso_kg') is not None:
            frete.carga.peso_kg = dados['peso_kg']
        self._repo.atualizar(id, frete.para_dicionario())
        return self._para_resposta(frete)

    def remover(self, id):
        if not self._repo.remover(id):
            raise NaoEncontradoError(f'frete {id} não encontrado')

    def cotacao(self, id):
        frete = self._buscar_objeto(id)
        detalhe = self._detalhar(frete.carga, frete.distancia_km)
        return {'frete_id': frete.id, 'cliente': frete.cliente.nome, **detalhe}

    def simular(self, dados):
        """Cotação antes de fechar o frete: calcula e não salva nada."""
        carga = criar_carga(dados.get('carga') or {})
        return self._detalhar(carga, dados.get('distancia_km'))
