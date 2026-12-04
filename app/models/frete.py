from app.models.excecoes import DadoInvalidoError


class Frete:
    """Composição: o frete GUARDA um objeto Carga e um objeto Cliente.

    Frete não é uma Carga (não herda dela): ele TEM uma carga.
    Os métodos de cálculo usam os objetos guardados.
    """

    def __init__(self, id, carga, cliente, distancia_km):
        self._id = id
        self._carga = carga        # o objeto Carga inteiro (Comum, Fragil ou Refrigerada)
        self._cliente = cliente    # o objeto Cliente inteiro, não só o id
        self.distancia_km = distancia_km

    @property
    def id(self):
        return self._id

    @property
    def carga(self):
        return self._carga

    @property
    def cliente(self):
        return self._cliente

    @property
    def distancia_km(self):
        return self._distancia_km

    @distancia_km.setter
    def distancia_km(self, valor):
        if valor is None or valor <= 0:
            raise DadoInvalidoError('a distância precisa ser maior que zero')
        self._distancia_km = valor

    # --- cálculo: o frete pergunta para a carga, seja ela de que tipo for ---
    def valor_total(self):
        return self._carga.custo(self._distancia_km)   # polimorfismo: sem if de tipo

    def e_do_tipo(self, tipo):
        return self._carga.e_do_tipo(tipo)

    def para_dicionario(self):
        """Formato salvo no fretes.json: a carga vai junto, o cliente vai pelo id."""
        return {
            'id': self._id,
            'cliente_id': self._cliente.id,
            'distancia_km': self._distancia_km,
            'carga': self._carga.para_dicionario(),
        }

    def __repr__(self):
        return f'Frete({self._id}, {self._carga!r}, {self._distancia_km} km)'
