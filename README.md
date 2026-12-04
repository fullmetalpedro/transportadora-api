# Transportadora API

Backend da prova final de **Programação Orientada a Objetos** (Tema 4 · Transportadora),
em Python com FastAPI, nas quatro camadas do repositório modelo `kioferta-api`.

A transportadora cadastra clientes e fretes. Cada frete leva uma carga, que pode ser
**comum**, **frágil** ou **refrigerada**, e o preço muda conforme o tipo.

---

## Como rodar

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux e macOS

pip install -r requirements.txt
uvicorn main:app --reload
```

Abra `http://127.0.0.1:8000/docs`.

## Como testar

```bash
pytest
```

---

## A estrutura

```
transportadora-api/
├── main.py                     liga as rotas e o tratador de erros
├── requirements.txt
├── pytest.ini                  diz ao pytest onde está o código
├── docs/diagrama-classes.*     diagrama de classes (draw.io, Mermaid e PNG)
├── app/
│   ├── data/                   arquivos .json e o repositório
│   │   ├── repositorio.py      Repositorio (abstrata) + RepositorioJson
│   │   ├── clientes.json
│   │   └── fretes.json
│   ├── models/                 classes do domínio e regras
│   │   ├── excecoes.py         ErroNegocio + 3 filhas
│   │   ├── carga.py            Carga (abstrata) + Comum, Fragil, Refrigerada
│   │   ├── cliente.py          Cliente
│   │   └── frete.py            Frete (compõe Carga e Cliente)
│   ├── controllers/            casos de uso: chamam models e repositório
│   │   ├── cliente_controller.py
│   │   └── frete_controller.py
│   └── routes/                 FastAPI: recebem a requisição, devolvem a resposta
│       ├── schemas.py          formato da entrada (Pydantic)
│       ├── erros_http.py       exceção → código HTTP
│       ├── cliente_routes.py
│       └── frete_routes.py
└── tests/                      pytest
```

```
main.py  →  routes/  →  controllers/  →  models/
                              ↘  data/ (RepositorioJson)
```

A seta aponta só para baixo. Nenhum arquivo de `models/` importa FastAPI, e nenhuma
regra de negócio fica em `routes/`.

---

## Regras de negócio

Os valores são constantes de classe em `app/models/carga.py` e `app/models/cliente.py`.

| Regra | Descrição | Valor escolhido | Onde mora |
|---|---|---|---|
| RN01 | `custo(km)` polimórfico. Base para todos: `km × R$ 2,50 + peso × R$ 0,40` | comum = base; frágil = base + seguro de 3% do valor declarado; refrigerada = base + R$ 150,00 fixos | `custo()` em cada filha |
| RN02 | Peso máximo por tipo | comum 3.000 kg; frágil 500 kg; refrigerada 1.500 kg | setter `peso_kg` + `PESO_MAXIMO` |
| RN03 | Distância maior que zero | `km > 0` | setter `distancia_km` e `custo_base()` |
| RN04 | Carga frágil exige valor declarado | maior que zero | setter `valor_declarado` |
| RN05 | Carga refrigerada exige temperatura de transporte | entre −25 °C e 8 °C | setter `temperatura` |
| RN06 | Cliente tem CPF ou CNPJ, sem repetir | 11 ou 14 dígitos; repetido = 409 | setter `documento` + controller |
| RN07 | Descrição da carga e nome do cliente não podem ser vazios | — | setters |

---

## Diagrama de classes

![diagrama](docs/diagrama-classes.png)

Fonte editável: [`docs/diagrama-classes.drawio`](docs/diagrama-classes.drawio) (abrir em app.diagrams.net). Além das classes do modelo, o `.drawio` mostra os controllers, o repositório e as exceções.

- **Classe abstrata:** `Carga(ABC)` com `@abstractmethod custo(km)`. `Carga(...)` dá `TypeError`.
- **Herança:** `Comum`, `Fragil` e `Refrigerada` chamam `super().__init__()`.
- **Polimorfismo:** `frete.valor_total()` chama `carga.custo(km)` sem saber o tipo.
  O dicionário `TIPOS_CARGA` transforma o texto do JSON na classe certa, sem `if`.
- **Encapsulamento:** atributos protegidos (`_peso_kg`) e `@property` com setter que valida.
- **Composição:** `Frete` guarda o objeto `Carga` (que é salvo dentro do frete) e o objeto `Cliente`.

---

## Erros

| Exceção | Código HTTP | Quando acontece |
|---|---|---|
| `NaoEncontradoError` | 404 | frete ou cliente com id que não existe |
| `ConflitoError` | 409 | cliente com documento já cadastrado |
| `DadoInvalidoError` | 422 | peso acima do máximo, distância ≤ 0, tipo de carga desconhecido, frágil sem valor declarado, temperatura fora da faixa, documento ou nome inválido |
| (Pydantic) | 422 | campo faltando ou com tipo errado no JSON |

A tradução fica em `app/routes/erros_http.py`, registrada no `main.py`.
