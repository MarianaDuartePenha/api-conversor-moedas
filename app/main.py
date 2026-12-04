from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(
    title="API Conversor de Moedas",
    description="Converte valores entre moedas com consulta a taxa externa e fallback local.",
    version="1.0.0",
)

# Fallback usado quando a API externa estiver indisponível (taxas aproximadas).
FALLBACK_RATES: dict[str, float] = {
    "USD": 1.0,
    "BRL": 5.10,
    "EUR": 0.92,
    "GBP": 0.79,
    "ARS": 900.0,
    "CLP": 930.0,
}


class ConversaoRequest(BaseModel):
    valor: float = Field(gt=0, description="Valor a converter")
    de: str = Field(min_length=3, max_length=3, description="Moeda de origem (ISO 4217)")
    para: str = Field(min_length=3, max_length=3, description="Moeda de destino (ISO 4217)")


class ConversaoResponse(BaseModel):
    valor_origem: float
    moeda_origem: str
    valor_convertido: float
    moeda_destino: str
    taxa: float
    fonte: str


def _normalizar(moeda: str) -> str:
    return moeda.strip().upper()


async def obter_taxa(de: str, para: str) -> tuple[float, str]:
    de, para = _normalizar(de), _normalizar(para)
    if de == para:
        return 1.0, "identidade"

    url = "https://api.exchangerate.host/latest"
    params = {"base": de, "symbols": para}
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data: dict[str, Any] = resp.json()
        taxa = (data.get("rates") or {}).get(para)
        if taxa and float(taxa) > 0:
            return float(taxa), "exchangerate.host"
    except Exception:
        pass

    # fallback local
    if de in FALLBACK_RATES and para in FALLBACK_RATES:
        taxa = FALLBACK_RATES[para] / FALLBACK_RATES[de]
        return taxa, "fallback-local"

    raise HTTPException(status_code=400, detail=f"Par de moedas não suportado: {de}/{para}")


def _arredondar(valor: float) -> float:
    return float(Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/moedas")
def moedas():
    return {"moedas": sorted(FALLBACK_RATES.keys()), "observacao": "Lista do fallback local; a API externa aceita outras moedas."}


@app.get("/taxa")
async def taxa(de: str = Query(min_length=3, max_length=3), para: str = Query(min_length=3, max_length=3)):
    valor_taxa, fonte = await obter_taxa(de, para)
    return {"de": _normalizar(de), "para": _normalizar(para), "taxa": valor_taxa, "fonte": fonte}


@app.post("/converter", response_model=ConversaoResponse)
async def converter(payload: ConversaoRequest):
    de, para = _normalizar(payload.de), _normalizar(payload.para)
    valor_taxa, fonte = await obter_taxa(de, para)
    convertido = payload.valor * valor_taxa
    return ConversaoResponse(
        valor_origem=payload.valor,
        moeda_origem=de,
        valor_convertido=_arredondar(convertido),
        moeda_destino=para,
        taxa=round(valor_taxa, 6),
        fonte=fonte,
    )
