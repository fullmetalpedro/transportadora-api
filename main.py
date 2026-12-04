from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.cliente_routes import router as cliente_router
from app.routes.erros_http import registrar_tratadores
from app.routes.frete_routes import router as frete_router

app = FastAPI(title='Transportadora API', version='1.0')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['*'],
    allow_headers=['*'],
)

registrar_tratadores(app)

app.include_router(cliente_router)
app.include_router(frete_router)


@app.get('/')
def raiz():
    return {'api': 'Transportadora', 'docs': '/docs'}
