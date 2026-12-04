from abc import ABC, abstractmethod

from app.models.excecoes import DadoInvalidoError


class Carga(ABC):
    """Topo da hierarquia. Não existe "carga genérica": só Comum, Fragil ou Refrigerada.

    Por isso a classe é abstrata: Carga(...) dá TypeError.
    """

    # valores que valem para todos os tipos (decisão do grupo, ver RN04)
    PRECO_POR_KM = 2.50       # R$ por km rodado
    PRECO_POR_KG = 0.40       # R$ por kg transportado

    # cada filha define os seus
    TIPO = ''
    PESO_MAXIMO = 0
    DESCRICAO_ADICIONAL = ''

    def __init__(self, descricao, peso_kg):
        # o construtor passa pelos setters: o objeto já nasce válido
        self.descricao = descricao
        self.peso_kg = peso_kg

    # --- encapsulamento: leitura e escrita com regra ---
    @property
    def tipo(self):
        return self.TIPO

    @property
    def descricao(self):
        return self._descricao

    @descricao.setter
    def descricao(self, valor):
        if valor is None or str(valor).strip() == '':
            raise DadoInvalidoError('a descrição da carga não pode ser vazia')
        self._descricao = str(valor).strip()

    @property
    def peso_kg(self):
        return self._peso_kg

    @peso_kg.setter
    def peso_kg(self, valor):
        if valor is None or valor <= 0:
            raise DadoInvalidoError('o peso precisa ser maior que zero')
        # self.PESO_MAXIMO muda conforme a filha: polimorfismo por constante de classe
        if valor > self.PESO_MAXIMO:
            raise DadoInvalidoError(
                f'carga {self.TIPO} aceita no máximo {self.PESO_MAXIMO} kg'
            )
        self._peso_kg = valor

    # --- cálculo ---
    def custo_base(self, km):
        """Parte do custo que é igual para todos os tipos."""
        if km is None or km <= 0:
            raise DadoInvalidoError('a distância precisa ser maior que zero')
        return round(km * self.PRECO_POR_KM + self._peso_kg * self.PRECO_POR_KG, 2)

    @abstractmethod
    def custo(self, km):
        """Cada filha diz quanto custa levar a carga por km."""

    # --- comportamento usado pelo controller ---
    def e_do_tipo(self, tipo):
        return self.TIPO == str(tipo).strip().lower()

    def para_dicionario(self):
        return {
            'tipo': self.TIPO,
            'descricao': self._descricao,
            'peso_kg': self._peso_kg,
        }

    @classmethod
    def de_dicionario(cls, dados):
        return cls(dados.get('descricao'), dados.get('peso_kg'))

    def __repr__(self):
        return f'{self.__class__.__name__}({self._descricao}, {self._peso_kg} kg)'


class Comum(Carga):
    TIPO = 'comum'
    PESO_MAXIMO = 3000
    DESCRICAO_ADICIONAL = 'sem adicional'

    def __init__(self, descricao, peso_kg):
        # a comum não tem atributo próprio; o __init__ fica explícito
        # para mostrar que toda filha passa pelo construtor da base
        super().__init__(descricao, peso_kg)

    def custo(self, km):
        return self.custo_base(km)


class Fragil(Carga):
    TIPO = 'fragil'
    PESO_MAXIMO = 500
    PERCENTUAL_SEGURO = 0.03
    DESCRICAO_ADICIONAL = f'seguro de {PERCENTUAL_SEGURO:.0%} sobre o valor declarado'

    def __init__(self, descricao, peso_kg, valor_declarado):
        super().__init__(descricao, peso_kg)
        self.valor_declarado = valor_declarado

    @property
    def valor_declarado(self):
        return self._valor_declarado

    @valor_declarado.setter
    def valor_declarado(self, valor):
        if valor is None or valor <= 0:
            raise DadoInvalidoError('carga frágil exige valor declarado maior que zero')
        self._valor_declarado = valor

    def seguro(self):
        return round(self._valor_declarado * self.PERCENTUAL_SEGURO, 2)

    def custo(self, km):
        return round(self.custo_base(km) + self.seguro(), 2)

    def para_dicionario(self):
        return {**super().para_dicionario(), 'valor_declarado': self._valor_declarado}

    @classmethod
    def de_dicionario(cls, dados):
        return cls(dados.get('descricao'), dados.get('peso_kg'), dados.get('valor_declarado'))


class Refrigerada(Carga):
    TIPO = 'refrigerada'
    PESO_MAXIMO = 1500
    TAXA_REFRIGERACAO = 150.00
    TEMPERATURA_MINIMA = -25
    TEMPERATURA_MAXIMA = 8
    DESCRICAO_ADICIONAL = f'taxa fixa de refrigeração de R$ {TAXA_REFRIGERACAO:.2f}'.replace('.', ',')

    def __init__(self, descricao, peso_kg, temperatura):
        super().__init__(descricao, peso_kg)
        self.temperatura = temperatura

    @property
    def temperatura(self):
        return self._temperatura

    @temperatura.setter
    def temperatura(self, valor):
        if valor is None:
            raise DadoInvalidoError('carga refrigerada exige a temperatura de transporte')
        if not self.TEMPERATURA_MINIMA <= valor <= self.TEMPERATURA_MAXIMA:
            raise DadoInvalidoError(
                f'temperatura deve ficar entre {self.TEMPERATURA_MINIMA} e '
                f'{self.TEMPERATURA_MAXIMA} °C'
            )
        self._temperatura = valor

    def custo(self, km):
        return round(self.custo_base(km) + self.TAXA_REFRIGERACAO, 2)

    def para_dicionario(self):
        return {**super().para_dicionario(), 'temperatura': self._temperatura}

    @classmethod
    def de_dicionario(cls, dados):
        return cls(dados.get('descricao'), dados.get('peso_kg'), dados.get('temperatura'))


# o valor do dicionário é a própria CLASSE: o texto do JSON vira o objeto certo, sem if
TIPOS_CARGA = {
    'comum': Comum,
    'fragil': Fragil,
    'refrigerada': Refrigerada,
}


def criar_carga(dados):
    tipo = str(dados.get('tipo', '')).strip().lower()
    classe = TIPOS_CARGA.get(tipo)
    if classe is None:
        raise DadoInvalidoError(f'tipo de carga inválido; use: {", ".join(TIPOS_CARGA)}')
    return classe.de_dicionario(dados)
