"""Ponto de entrada da API. Execute com: uv run fastapi dev app/main.py"""

from fastapi import Depends, FastAPI

from app.routers import llm_router, operacoes_router
from app.utils import common_api_token

# Descrição dos grupos de rotas exibidos no /docs.
tags_metadata = [
    {"name": "IA", "description": "Geração de texto com IA (Groq)."},
    {"name": "Operações", "description": "Operações matemáticas e calculadora."},
]

app = FastAPI(
    title="API da aula",
    summary="API desenvolvida na disciplina de Construção de APIs para IA",
    description=(
        "Todas as rotas exigem o header **`api-token`** "
        "(valor definido em `API_TOKEN` no `.env`)."
    ),
    version="0.1",
    contact={
        "name": "Rogério Rodrigues Carvalho",
        "url": "https://github.com/rogerior/",
        "email": "rogerior@ufg.br",
    },
    license_info={
        "name": "Apache 2.0",
        "url": "https://www.apache.org/licenses/LICENSE-2.0.html",
    },
    openapi_tags=tags_metadata,
    # Aplica a validação do token em todas as rotas.
    dependencies=[Depends(common_api_token)],
)

# Registra as rotas de cada módulo com um prefixo na URL.
app.include_router(llm_router.router, tags=["IA"], prefix="/ia")
app.include_router(operacoes_router.router, tags=["Operações"], prefix="/operacoes")
