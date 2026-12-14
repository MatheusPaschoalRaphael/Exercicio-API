import logging
import os
from enum import Enum

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, status
from groq import Groq
from pydantic import BaseModel

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("fastapi")
logger.info("Mensagem informativa")
logger.warning("Mensagem de alerta")
logger.error("Mensagem de erro")
logger.critical("Mensagem crítica")


API_TOKEN = os.getenv("API_TOKEN")
groq_api_key = os.getenv("GROQ_API_KEY")


def common_api_token(api_token: str = Header()):
    logger.info(f"Verificando token: {api_token}")

    if api_token != API_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
        )
    logger.info(f"Token válido: {api_token}")
    return {"api_token": api_token}


app = FastAPI(
    title="API da aula",
    summary="API desenvolvida na disciplina de Construção de APIs para IA",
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
    dependencies=[Depends(common_api_token)],
)


class Numeros(BaseModel):
    numero1: int
    numero2: int


class Resultado(BaseModel):
    resultado: float


class ResultadoDivisao(BaseModel):
    resultado: float


class TipoOperacao(str, Enum):
    soma = "soma"
    subtracao = "subtracao"
    multiplicacao = "multiplicacao"
    divisao = "divisao"


class HistoriaInput(BaseModel):
    tema: str


class HistoriaOutput(BaseModel):
    historia: str

#calculadora
class NumerosCalculadora(BaseModel):
    numero1: float
    numero2: float
#calculadora
class ResultadoMultiplicacao(BaseModel):
    resultado: float
    mensagem: str | None = None


# soma - Formato 1
# http://localhost:8000/soma/10/20
@app.post(
    "/v1/soma/{numero1}/{numero2}",
    response_model=Resultado,
    summary="Soma dois números inteiros",
    description="Recebe dois números inteiros e retorna a soma",
    tags=["Operações matemáticas"],
    status_code=status.HTTP_200_OK,
    deprecated=True,
)
def soma(numero1: int, numero2: int):
    total = numero1 + numero2
    return {"resultado": total}


# soma - Formato 2
# http://localhost:8000/soma_formato2?numero1=10&numero2=20
@app.post(
    "/v2/soma",
    tags=["Operações matemáticas"],
    status_code=status.HTTP_200_OK,
)
def soma_formato2(numero1: int, numero2: int) -> Resultado:
    total = numero1 + numero2
    logger.info(f"Resultado da soma (formato 2): {total}")
    return {"resultado": total}


# soma - Formato 3
@app.post(
    "/v3/soma",
    response_model=Resultado,
    tags=["Operações matemáticas"],
    status_code=status.HTTP_200_OK,
)
def soma_formato3(numeros: Numeros):
    total = numeros.numero1 + numeros.numero2
    logger.info(f"Resultado da soma (formato 3): {total}")
    return {"resultado": total}


@app.post(
    "/v1/divisao",
    tags=["Operações matemáticas"],
    status_code=status.HTTP_200_OK,
    response_model=ResultadoDivisao,
)
def divisao(numeros: Numeros):
    if numeros.numero2 == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Divisão por zero"
        )
    logger.info(f"Resultado da divisão: {numeros.numero1 / numeros.numero2}")
    return {"resultado": numeros.numero1 / numeros.numero2}


@app.post(
    "/v1/operacao_matematica",
    tags=["Operações matemáticas"],
    status_code=status.HTTP_200_OK,
    response_model=ResultadoDivisao,
)
def operacao_matematica(numeros: Numeros, operacao: TipoOperacao):
    logger.info(f"Realizando operação: {operacao}")
    if operacao == TipoOperacao.soma:
        resultado = numeros.numero1 + numeros.numero2
    elif operacao == TipoOperacao.subtracao:
        resultado = numeros.numero1 - numeros.numero2
    elif operacao == TipoOperacao.multiplicacao:
        resultado = numeros.numero1 * numeros.numero2
    elif operacao == TipoOperacao.divisao:
        if numeros.numero2 == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Divisão por zero",
            )
        resultado = numeros.numero1 / numeros.numero2
    return {"resultado": resultado}


@app.post(
    "/gerar_historia/v1",
    tags=["IA"],
    status_code=status.HTTP_200_OK,
    response_model=HistoriaOutput,
)
def gerar_historia(historia: HistoriaInput):
    logger.info(f"Gerando história com o tema: {historia.tema}")

    # Montar o prompt
    prompt = f"Escreva uma história sobre o tema: {historia.tema}"

    # Fazer requisição para o GROQ, enviando o prompt
    logger.info(f"Enviando prompt para o GROQ: {prompt}")
    client = Groq(api_key=groq_api_key)

    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        model="openai/gpt-oss-20b",
    )
    logger.info("Prompt executado com sucesso no GROQ")

    # Pegar a resposta do GROQ (a história gerada)
    # Retornar a história para o usuário
    texto = chat_completion.choices[0].message.content
    logger.info(f"História gerada (primeiros 50 caracteres): {texto[:50]}...")

    return {"historia": texto}

# ---------------- Calculadora ----------------
@app.post("/calculadora/soma", response_model=Resultado, tags=["Calculadora"])
def calculadora_soma(numeros: NumerosCalculadora):
    return {"resultado": numeros.numero1 + numeros.numero2}


@app.post("/calculadora/subtracao", response_model=Resultado, tags=["Calculadora"])
def calculadora_subtracao(numeros: NumerosCalculadora):
    return {"resultado": numeros.numero1 - numeros.numero2}


@app.post("/calculadora/multiplicacao", response_model=ResultadoMultiplicacao, tags=["Calculadora"])
def calculadora_multiplicacao(numeros: NumerosCalculadora):
    if numeros.numero1 == 0 or numeros.numero2 == 0:
        return {
            "resultado": 0,
            "mensagem": "Um dos números é zero, qualquer número multiplicado por zero é igual a zero",
        }
    return {"resultado": numeros.numero1 * numeros.numero2}


@app.post("/calculadora/divisao", response_model=Resultado, tags=["Calculadora"])
def calculadora_divisao(numeros: NumerosCalculadora):
    if numeros.numero2 == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Divisão por zero",
        )
    return {"resultado": numeros.numero1 / numeros.numero2}