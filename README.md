# API Conversor de Moedas

Projeto 2/5 do portfólio de APIs REST em Python — nível **simples**.

API REST que converte valores entre moedas. Consulta taxas em tempo real (exchangerate.host) com **fallback** para taxas configuráveis, validação de entrada e tratamento de erros de integração externa.

## Por que este projeto é relevante
Demonstra consumo de API externa, tratamento de falhas, validação com Pydantic e testes com mock — situações comuns em integrações de backend.

## Stack
- Python 3.12 + FastAPI
- HTTPX (cliente HTTP)
- Pytest + mock de integração externa
- Docker

## Endpoints
| Método | Rota | Descrição |
|---|---|---|
| GET | `/health` | Status da API |
| GET | `/moedas` | Lista moedas suportadas no fallback |
| GET | `/taxa?de=USD&para=BRL` | Obtém taxa de câmbio |
| POST | `/converter` | Converte um valor |

### Exemplo
```bash
curl -X POST http://localhost:8000/converter \
  -H "Content-Type: application/json" \
  -d '{"valor": 100, "de": "USD", "para": "BRL"}'
```

Resposta:
```json
{
  "valor_origem": 100.0,
  "moeda_origem": "USD",
  "valor_convertido": 512.34,
  "moeda_destino": "BRL",
  "taxa": 5.1234,
  "fonte": "exchangerate.host"
}
```

## Como rodar
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Testes
```bash
pytest -q
```
