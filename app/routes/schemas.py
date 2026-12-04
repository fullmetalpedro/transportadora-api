"""Schemas do Pydantic: conferem só o FORMATO do que chega (tipos e campos).

As REGRAS (peso máximo, distância > 0, documento válido...) ficam nas models.
"""
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ClienteEntrada(BaseModel):
    nome: str
    documento: str

    model_config = ConfigDict(json_schema_extra={'examples': [
        {'nome': 'Padaria Central', 'documento': '11.222.333/0001-81'},
    ]})


class CargaEntrada(BaseModel):
    tipo: str
    descricao: str
    peso_kg: float
    valor_declarado: Optional[float] = None   # usado pela carga frágil
    temperatura: Optional[float] = None       # usado pela carga refrigerada


class FreteEntrada(BaseModel):
    cliente_id: int
    distancia_km: float
    carga: CargaEntrada

    model_config = ConfigDict(json_schema_extra={'examples': [
        {
            'cliente_id': 2,
            'distancia_km': 60,
            'carga': {
                'tipo': 'fragil',
                'descricao': 'Espelhos',
                'peso_kg': 80,
                'valor_declarado': 2500,
            },
        },
    ]})


class FreteAlteracao(BaseModel):
    distancia_km: Optional[float] = None
    descricao: Optional[str] = None
    peso_kg: Optional[float] = None

    model_config = ConfigDict(json_schema_extra={'examples': [
        {'distancia_km': 150},
    ]})


class CotacaoEntrada(BaseModel):
    distancia_km: float
    carga: CargaEntrada

    model_config = ConfigDict(json_schema_extra={'examples': [
        {
            'distancia_km': 200,
            'carga': {
                'tipo': 'refrigerada',
                'descricao': 'Sorvetes',
                'peso_kg': 600,
                'temperatura': -18,
            },
        },
    ]})
