import pytest

from app.data.repositorio import Repositorio, RepositorioJson


# tmp_path é uma pasta temporária do pytest: os testes não mexem nos .json de verdade

def test_repositorio_abstrato_nao_pode_ser_instanciado():
    with pytest.raises(TypeError):
        Repositorio()


def test_dados_continuam_depois_de_reiniciar(tmp_path):
    arquivo = tmp_path / 'teste.json'
    RepositorioJson(arquivo).inserir({'nome': 'a'})
    reaberto = RepositorioJson(arquivo)          # como se o servidor reiniciasse
    assert reaberto.buscar(1) == {'id': 1, 'nome': 'a'}


def test_repositorio_gera_ids_em_sequencia(tmp_path):
    repo = RepositorioJson(tmp_path / 'teste.json')
    assert repo.inserir({'x': 1})['id'] == 1
    assert repo.inserir({'x': 2})['id'] == 2


def test_atualizar_troca_o_registro(tmp_path):
    repo = RepositorioJson(tmp_path / 'teste.json')
    repo.inserir({'x': 1})
    repo.atualizar(1, {'x': 99})
    assert repo.buscar(1) == {'id': 1, 'x': 99}


def test_remover_apaga_e_avisa_quando_nao_existe(tmp_path):
    repo = RepositorioJson(tmp_path / 'teste.json')
    repo.inserir({'x': 1})
    assert repo.remover(1) is True
    assert repo.remover(1) is False
    assert repo.listar() == []
