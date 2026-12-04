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

