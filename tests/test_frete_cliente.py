import pytest

from app.models.carga import Carga, Fragil, Refrigerada
from app.models.cliente import Cliente
from app.models.excecoes import DadoInvalidoError
from app.models.frete import Frete


@pytest.fixture
def cliente():
    return Cliente(1, 'Ana Souza', '123.456.789-09')


# --- composição ---

def test_frete_guarda_os_objetos_carga_e_cliente(cliente):
    carga = Fragil('Taças', 40, 3000)
    frete = Frete(1, carga, cliente, 100)
    assert frete.carga is carga
    assert frete.cliente is cliente
    assert isinstance(frete.carga, Carga)


def test_valor_total_do_frete_usa_o_custo_da_carga(cliente):
    carga = Refrigerada('Laticínios', 800, 4)
    frete = Frete(1, carga, cliente, 120)
    assert frete.valor_total() == carga.custo(120)


# --- RN03: distância maior que zero, também no frete ---

def test_frete_com_distancia_zero_e_recusado(cliente):
    with pytest.raises(DadoInvalidoError):
        Frete(1, Fragil('Taças', 40, 3000), cliente, 0)


def test_alterar_distancia_para_negativa_e_recusado(cliente):
    frete = Frete(1, Fragil('Taças', 40, 3000), cliente, 100)
    with pytest.raises(DadoInvalidoError):
        frete.distancia_km = -5
    assert frete.distancia_km == 100


# --- cliente ---

def test_cliente_guarda_so_os_digitos_do_documento(cliente):
    assert cliente.documento == '12345678909'


def test_cliente_com_documento_invalido_e_recusado():
    with pytest.raises(DadoInvalidoError):
        Cliente(1, 'Ana', '123')


def test_cliente_com_nome_vazio_e_recusado():
    with pytest.raises(DadoInvalidoError):
        Cliente(1, '  ', '12345678909')


def test_id_do_cliente_nao_tem_setter(cliente):
    with pytest.raises(AttributeError):
        cliente.id = 99
