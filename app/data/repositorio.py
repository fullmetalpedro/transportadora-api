import json
from abc import ABC, abstractmethod
from pathlib import Path

PASTA_DADOS = Path(__file__).parent


class Repositorio(ABC):
    """Contrato: qualquer forma de guardar dados precisa saber fazer isto.

    Hoje é arquivo JSON. Se um dia virar banco, nasce outra filha e o
    controller não muda.
    """

    @abstractmethod
    def listar(self):
        """Devolve a lista de registros (dicionários)."""

    @abstractmethod
    def buscar(self, id):
        """Devolve o registro com esse id, ou None."""

    @abstractmethod
    def inserir(self, dados):
        """Gera o id, salva e devolve o registro salvo."""

    @abstractmethod
    def atualizar(self, id, dados):
        """Troca o registro inteiro; devolve o registro salvo ou None."""

    @abstractmethod
    def remover(self, id):
        """Apaga o registro; devolve True se apagou, False se não existia."""


class RepositorioJson(Repositorio):
    """Guarda uma lista de dicionários num arquivo app/data/<nome>.json."""

    def __init__(self, caminho):
        self._caminho = Path(caminho)
        if not self._caminho.exists():
            self._gravar([])

    # --- acesso ao arquivo (protegido: só a própria classe usa) ---
    def _ler(self):
        with open(self._caminho, encoding='utf-8') as arquivo:
            return json.load(arquivo)

    def _gravar(self, registros):
        self._caminho.parent.mkdir(parents=True, exist_ok=True)
        with open(self._caminho, 'w', encoding='utf-8') as arquivo:
            json.dump(registros, arquivo, ensure_ascii=False, indent=2)

    def _proximo_id(self, registros):
        return max((r['id'] for r in registros), default=0) + 1

    # --- contrato do Repositorio ---
    def listar(self):
        return self._ler()

    def buscar(self, id):
        return next((r for r in self._ler() if r['id'] == id), None)

    def inserir(self, dados):
        registros = self._ler()
        novo = {'id': self._proximo_id(registros)}
        novo.update({chave: valor for chave, valor in dados.items() if chave != 'id'})
        registros.append(novo)
        self._gravar(registros)
        return novo

    def atualizar(self, id, dados):
        registros = self._ler()
        for posicao, registro in enumerate(registros):
            if registro['id'] == id:
                atualizado = {'id': id}
                atualizado.update({c: v for c, v in dados.items() if c != 'id'})
                registros[posicao] = atualizado
                self._gravar(registros)
                return atualizado
        return None

    def remover(self, id):
        registros = self._ler()
        restantes = [r for r in registros if r['id'] != id]
        if len(restantes) == len(registros):
            return False
        self._gravar(restantes)
        return True
