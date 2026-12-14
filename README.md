# Exercício API
API de operações matemáticas feita com FastAPI.

## Pré-requisitos

- Python 3.12 ou superior
- [uv](https://docs.astral.sh/uv/) (recomendado) ou `pip`

## Opção 1: com uv (recomendado)

O `uv` cria o ambiente virtual (`.venv`) e instala as bibliotecas a partir do `pyproject.toml` e do `uv.lock`.

```bash
uv sync
uv run fastapi dev main.py
```

## Opção 2: com pip

Crie e ative o ambiente virtual:

```bash
python -m venv .venv
```

| Sistema | Ativar o ambiente |
|---|---|
| Windows (PowerShell) | `.\.venv\Scripts\Activate.ps1` |
| Linux / macOS | `source .venv/bin/activate` |

Instale as bibliotecas e execute:

```bash
pip install "fastapi[standard]"
fastapi dev main.py
```

## Acessando a API

- API: http://127.0.0.1:8000
- Documentação interativa: http://127.0.0.1:8000/docs

Todas as rotas exigem o header `api-token` com o valor `123`. No `/docs`, preencha esse campo antes de executar cada rota.

Exemplo:

```bash
curl -X POST "http://127.0.0.1:8000/v1/operacao_matematica?operacao=soma" \
  -H "api-token: 123" \
  -H "Content-Type: application/json" \
  -d '{"numero1": 10, "numero2": 4}'
```
