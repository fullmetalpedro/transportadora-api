from app.models.excecoes import DadoInvalidoError


class Cliente:
    """Quem contrata o frete. Pode ser pessoa física (CPF) ou empresa (CNPJ)."""

    TAMANHOS_DOCUMENTO = (11, 14)  # CPF ou CNPJ, só os dígitos

    def __init__(self, id, nome, documento):
        self._id = id
        self.nome = nome
        self.documento = documento

    @property
    def id(self):
        return self._id  # sem setter: identidade não muda

    @property
    def nome(self):
        return self._nome

    @nome.setter
    def nome(self, valor):
        if valor is None or str(valor).strip() == '':
            raise DadoInvalidoError('o nome do cliente não pode ser vazio')
        self._nome = str(valor).strip()

    @property
    def documento(self):
        return self._documento

    @documento.setter
    def documento(self, valor):
        # aceita "123.456.789-09" e guarda só "12345678909"
        digitos = ''.join(c for c in str(valor or '') if c.isdigit())
        if len(digitos) not in self.TAMANHOS_DOCUMENTO:
            raise DadoInvalidoError('documento deve ser um CPF (11 dígitos) ou CNPJ (14 dígitos)')
        self._documento = digitos

    def tem_documento(self, documento):
        return self._documento == documento

    def para_dicionario(self):
        return {'id': self._id, 'nome': self._nome, 'documento': self._documento}

    @classmethod
    def de_dicionario(cls, dados):
        return cls(dados.get('id'), dados.get('nome'), dados.get('documento'))

    def __repr__(self):
        return f'Cliente({self._nome})'
