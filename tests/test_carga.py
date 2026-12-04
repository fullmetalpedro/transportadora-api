import pytest

from app.models.carga import Carga, Comum, Fragil, Refrigerada, criar_carga
from app.models.excecoes import DadoInvalidoError


# --- classe abstrata e herança ---

def test_carga_abstrata_nao_pode_ser_instanciada():
    with pytest.raises(TypeError):
        Carga('qualquer coisa', 10)


def test_tres_filhas_herdam_de_carga():
    assert issubclass(Comum, Carga)
    assert issubclass(Fragil, Carga)
    assert issubclass(Refrigerada, Carga)


def test_cada_filha_implementa_o_proprio_custo():
    assert 'custo' in Comum.__dict__
    assert 'custo' in Fragil.__dict__
    assert 'custo' in Refrigerada.__dict__


def test_filha_passa_pela_validacao_da_base_com_super():
    # a descrição é validada em Carga.__init__; se a filha não chamasse super(), passaria
    with pytest.raises(DadoInvalidoError):
        Fragil('   ', 10, 1000)


# --- RN01: custo(km) polimórfico ---

def test_custo_comum_e_so_o_custo_base():
    carga = Comum('Sacos de adubo', 1000)
    # 100 km x 2,50 + 1000 kg x 0,40
    assert carga.custo(100) == 250 + 400


def test_custo_fragil_soma_seguro():
    carga = Fragil('Taças', 40, valor_declarado=3000)
    # base: 100 x 2,50 + 40 x 0,40 = 266; seguro: 3% de 3000 = 90
    assert carga.custo(100) == 266 + 90


def test_custo_refrigerada_soma_taxa_fixa():
    carga = Refrigerada('Laticínios', 800, temperatura=4)
    # base: 100 x 2,50 + 800 x 0,40 = 570; taxa fixa: 150
    assert carga.custo(100) == 570 + 150


def test_mesma_chamada_respostas_diferentes():
    cargas = [Comum('a', 100), Fragil('b', 100, 1000), Refrigerada('c', 100, 0)]
    custos = [c.custo(50) for c in cargas]   # nenhum if de tipo
    assert len(set(custos)) == 3


# --- RN02: peso máximo por tipo ---

def test_comum_acima_do_peso_maximo_e_recusada():
    with pytest.raises(DadoInvalidoError):
        Comum('Areia', Comum.PESO_MAXIMO + 1)


def test_fragil_acima_do_peso_maximo_e_recusada():
    with pytest.raises(DadoInvalidoError):
        Fragil('Vidros', Fragil.PESO_MAXIMO + 1, 1000)


def test_refrigerada_acima_do_peso_maximo_e_recusada():
    with pytest.raises(DadoInvalidoError):
        Refrigerada('Carnes', Refrigerada.PESO_MAXIMO + 1, -18)


def test_peso_no_limite_e_aceito():
    assert Fragil('Vidros', Fragil.PESO_MAXIMO, 1000).peso_kg == Fragil.PESO_MAXIMO


def test_peso_zero_ou_negativo_e_recusado():
    with pytest.raises(DadoInvalidoError):
        Comum('Caixas', 0)


def test_setter_tambem_valida_peso_depois_de_criado():
    carga = Fragil('Vidros', 100, 1000)
    with pytest.raises(DadoInvalidoError):
        carga.peso_kg = 9999
    assert carga.peso_kg == 100


# --- RN03: distância maior que zero ---

def test_custo_com_distancia_zero_e_recusado():
    with pytest.raises(DadoInvalidoError):
        Comum('Caixas', 10).custo(0)


def test_custo_com_distancia_negativa_e_recusado():
    with pytest.raises(DadoInvalidoError):
        Refrigerada('Frutas', 10, 5).custo(-30)


# --- regras próprias das filhas ---

def test_fragil_exige_valor_declarado():
    with pytest.raises(DadoInvalidoError):
        Fragil('Taças', 10, None)


def test_refrigerada_exige_temperatura_na_faixa():
    with pytest.raises(DadoInvalidoError):
        Refrigerada('Sorvete', 10, 30)


# --- criação a partir do JSON, sem if ---

def test_criar_carga_transforma_texto_na_classe_certa():
    carga = criar_carga({'tipo': 'Fragil', 'descricao': 'Espelho', 'peso_kg': 20,
                         'valor_declarado': 500})
    assert type(carga) is Fragil


def test_criar_carga_com_tipo_desconhecido_e_recusado():
    with pytest.raises(DadoInvalidoError):
        criar_carga({'tipo': 'perigosa', 'descricao': 'x', 'peso_kg': 1})
