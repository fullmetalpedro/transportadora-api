from pathlib import Path

import pytest

from app.controllers.cliente_controller import ClienteController
from app.controllers.frete_controller import FreteController
from app.data.repositorio import RepositorioJson
from app.models.excecoes import ConflitoError, DadoInvalidoError, NaoEncontradoError

RAIZ = Path(__file__).resolve().parent.parent


# tmp_path é uma pasta temporária do pytest: os testes não mexem nos .json de verdade
@pytest.fixture
def controllers(tmp_path):
    clientes = ClienteController(RepositorioJson(tmp_path / 'clientes.json'))
    fretes = FreteController(RepositorioJson(tmp_path / 'fretes.json'), clientes)
    clientes.criar({'nome': 'Mercado Bom Preço', 'documento': '12345678000190'})
    return clientes, fretes


def novo_frete(tipo='comum', **extra):
    carga = {'tipo': tipo, 'descricao': 'Caixas', 'peso_kg': 100, **extra}
    return {'cliente_id': 1, 'distancia_km': 100, 'carga': carga}


# --- 201, 404, 409 e 422 vindos do controller ---

def test_criar_frete_salva_e_calcula(controllers):
    _, fretes = controllers
    criado = fretes.criar(novo_frete('fragil', valor_declarado=1000))
    assert criado['id'] == 1
    assert criado['valor_total'] == 100 * 2.5 + 100 * 0.4 + 30
    assert fretes.buscar(1)['carga']['tipo'] == 'fragil'


def test_frete_de_cliente_inexistente_e_nao_encontrado(controllers):
    _, fretes = controllers
    with pytest.raises(NaoEncontradoError):
        fretes.criar({**novo_frete(), 'cliente_id': 99})


def test_buscar_frete_inexistente_e_nao_encontrado(controllers):
    _, fretes = controllers
    with pytest.raises(NaoEncontradoError):
        fretes.buscar(99)


def test_cliente_com_documento_repetido_e_conflito(controllers):
    clientes, _ = controllers
    with pytest.raises(ConflitoError):
        clientes.criar({'nome': 'Outro nome', 'documento': '12.345.678/0001-90'})


def test_frete_com_distancia_zero_nao_e_salvo(controllers):
    _, fretes = controllers
    with pytest.raises(DadoInvalidoError):
        fretes.criar({**novo_frete(), 'distancia_km': 0})
    assert fretes.listar() == []


def test_listar_filtra_por_tipo(controllers):
    _, fretes = controllers
    fretes.criar(novo_frete('comum'))
    fretes.criar(novo_frete('refrigerada', temperatura=-10))
    assert [f['carga']['tipo'] for f in fretes.listar('refrigerada')] == ['refrigerada']
    assert len(fretes.listar()) == 2


def test_alterar_peso_acima_do_maximo_nao_salva(controllers):
    _, fretes = controllers
    fretes.criar(novo_frete('fragil', valor_declarado=1000))
    with pytest.raises(DadoInvalidoError):
        fretes.alterar(1, {'peso_kg': 9999})
    assert fretes.buscar(1)['carga']['peso_kg'] == 100


def test_remover_frete(controllers):
    _, fretes = controllers
    fretes.criar(novo_frete())
    fretes.remover(1)
    with pytest.raises(NaoEncontradoError):
        fretes.buscar(1)


def test_cotacao_detalha_base_e_adicional(controllers):
    _, fretes = controllers
    fretes.criar(novo_frete('refrigerada', temperatura=2))
    cotacao = fretes.cotacao(1)
    assert cotacao['custo_base'] == 290
    assert cotacao['adicional'] == 150
    assert cotacao['total'] == 440


def test_simular_cotacao_nao_salva(controllers):
    _, fretes = controllers
    resultado = fretes.simular({'distancia_km': 100,
                                'carga': {'tipo': 'comum', 'descricao': 'x', 'peso_kg': 100}})
    assert resultado['total'] == 290
    assert fretes.listar() == []


# --- camadas: o checklist da prova, automatizado ---

def test_controllers_nao_perguntam_o_tipo():
    for arquivo in (RAIZ / 'app' / 'controllers').glob('*.py'):
        codigo = arquivo.read_text(encoding='utf-8')
        assert 'isinstance' not in codigo, arquivo.name
        assert 'tipo ==' not in codigo, arquivo.name
        assert 'type(' not in codigo, arquivo.name


def test_models_nao_conhecem_o_fastapi():
    for arquivo in (RAIZ / 'app' / 'models').glob('*.py'):
        codigo = arquivo.read_text(encoding='utf-8')
        assert 'fastapi' not in codigo.lower(), arquivo.name
        assert 'HTTPException' not in codigo, arquivo.name
