# API Conversor de Moedas

API em FastAPI para converter valores entre moedas. Ela consulta a cotação em uma API externa (exchangerate.host) e, se a consulta falhar, usa uma taxa local de fallback para não quebrar a resposta.

Fiz esse projeto para treinar consumo de API externa, validação de entrada e tratamento de erro (coisas bem comuns no dia a dia de backend).

## O que tem aqui
- `GET /health`
- `GET /moedas` (moedas do fallback)
- `GET /taxa?de=USD&para=BRL`
- `POST /converter`

Exemplo de request:

```bash
curl -X POST http://localhost:8000/converter   -H "Content-Type: application/json"   -d '{"valor": 100, "de": "USD", "para": "BRL"}'
```

## Rodando local
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Testes
Os testes usam mock da integração externa.

```bash
pytest -q
```

## Stack
Python 3.12, FastAPI, HTTPX, Pydantic, Pytest, Docker.
