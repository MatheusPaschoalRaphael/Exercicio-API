"""Configurações e funções compartilhadas: .env, logger, autenticação e chamada à Groq."""

import logging
import os

from dotenv import load_dotenv
from fastapi import Header, HTTPException, status
from groq import Groq, GroqError

# Carrega as variáveis do arquivo .env (API_TOKEN e GROQ_API_KEY).
load_dotenv()

# ---------------- Logger ----------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("fastapi")

# Exemplo dos níveis de log, exibido ao iniciar o servidor.
logger.info("Mensagem informativa")
logger.warning("Mensagem de alerta")
logger.error("Mensagem de erro")
logger.critical("Mensagem crítica")

# ---------------- Variáveis de ambiente ----------------
API_TOKEN = os.getenv("API_TOKEN")
groq_api_key = os.getenv("GROQ_API_KEY")

# Avisa logo na inicialização se faltar alguma configuração.
if not API_TOKEN:
    logger.warning("API_TOKEN não definido no .env: todas as rotas vão responder 401")
if not groq_api_key:
    logger.warning("GROQ_API_KEY não definida no .env: as rotas de IA não vão funcionar")


def get_logger():
    """Devolve o logger compartilhado da aplicação."""
    return logger


def common_api_token(api_token: str = Header(description="Token de acesso à API")):
    """Valida o header `api-token` em todas as rotas (registrado em app/main.py).

    Responde 401 se o token for diferente do API_TOKEN do .env.
    """
    logger.info(f"Verificando token: {api_token}")

    if api_token != API_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
        )
    logger.info(f"Token válido: {api_token}")
    return {"api_token": api_token}


def execute_prompt(prompt: str, model: str = "openai/gpt-oss-20b"):
    """Envia o prompt para a Groq e devolve o texto da resposta.

    Erros possíveis:
    - 500: GROQ_API_KEY não configurada.
    - 502: falha na Groq (chave inválida, sem internet, limite de uso) ou resposta vazia.
    """
    logger.info(f"Executando prompt: {prompt}")

    if not groq_api_key:
        logger.error("GROQ_API_KEY não definida no .env")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="GROQ_API_KEY não configurada no servidor",
        )

    try:
        client = Groq(api_key=groq_api_key)

        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=model,
        )
    except GroqError as erro:
        logger.error(f"Erro ao chamar o GROQ: {erro}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Erro ao chamar o GROQ: {erro}",
        ) from erro

    logger.info("Prompt executado com sucesso no GROQ")

    texto = chat_completion.choices[0].message.content
    if not texto:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="O GROQ não retornou nenhum texto",
        )

    return texto
