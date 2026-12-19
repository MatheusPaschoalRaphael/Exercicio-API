"""Rotas de IA. Prefixo: /ia (definido em app/main.py)."""

from fastapi import APIRouter, status

from app.models import HistoriaInput, HistoriaOutput
from app.utils import execute_prompt, get_logger

router = APIRouter()

logger = get_logger()


@router.post(
    "/gerar_historia/v1",
    status_code=status.HTTP_200_OK,
    response_model=HistoriaOutput,
    summary="Gera uma história a partir de um tema",
    description=(
        "Envia o tema para o modelo `openai/gpt-oss-20b` na Groq e devolve a história. "
        "Erros: 500 se a GROQ_API_KEY não estiver configurada; 502 se a Groq falhar."
    ),
)
def gerar_historia(historia: HistoriaInput):
    logger.info(f"Gerando história com o tema: {historia.tema}")

    prompt = f"Escreva uma história sobre o tema: {historia.tema}"

    historia = execute_prompt(prompt)

    logger.info(f"História gerada (primeiros 50 caracteres): {historia[:50]}...")

    return {"historia": historia}
