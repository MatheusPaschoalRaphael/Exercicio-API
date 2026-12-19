# Exercício API
API de operações matemáticas feita com FastAPI.

## Pré-requisitos

- Python 3.12 ou superior
- [uv](https://docs.astral.sh/uv/) (recomendado) ou `pip`

## Configuração (.env)

Copie o `.env.exemple` para `.env` e preencha as variáveis:

```
API_TOKEN=123
GROQ_API_KEY=sua-chave-da-groq
```

Sem o `API_TOKEN` no `.env`, todas as rotas respondem 401, mesmo com o header correto. O `GROQ_API_KEY` só é necessário para a rota `/ia/gerar_historia/v1`.

## Opção 1: com uv (recomendado)

O `uv` cria o ambiente virtual (`.venv`) e instala as bibliotecas a partir do `pyproject.toml` e do `uv.lock`.

```bash
uv sync
uv run fastapi dev app/main.py
```

## Opção 2: com pip

As opções 1 e 2 são alternativas: se você já rodou `uv sync`, o `.venv` já existe e este passo não é necessário.

Crie e ative o ambiente virtual:

```bash
python -m venv .venv
```

> Se aparecer `Permission denied: '...\.venv\Scripts\python.exe'`, o ambiente já está ativo e o Python está tentando sobrescrever a si mesmo. Rode `deactivate` antes ou simplesmente use o `.venv` existente.

| Sistema | Ativar o ambiente |
|---|---|
| Windows (PowerShell) | `.\.venv\Scripts\Activate.ps1` |
| Linux / macOS | `source .venv/bin/activate` |

Instale as bibliotecas e execute:

```bash
pip install "fastapi[standard]" groq python-dotenv
fastapi dev app/main.py
```

## Acessando a API

- API: http://127.0.0.1:8000
- Documentação interativa: http://127.0.0.1:8000/docs

Todas as rotas exigem o header `api-token` com o valor `123`. No `/docs`, preencha esse campo antes de executar cada rota.

A lista completa de rotas, parâmetros, respostas e erros está em [API.md](API.md).

Exemplo:

```bash
curl -X POST "http://127.0.0.1:8000/operacoes/v1/operacao_matematica?operacao=soma" \
  -H "api-token: 123" \
  -H "Content-Type: application/json" \
  -d '{"numero1": 10, "numero2": 4}'
```
