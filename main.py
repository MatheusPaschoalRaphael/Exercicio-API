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


@app.post("/v1/calculadora/subtracao", response_model=Resultado, tags=["Calculadora"])
def calculadora_subtracao(numeros: NumerosCalculadora):
    return {"resultado": numeros.numero1 - numeros.numero2}


@app.post("/v1/calculadora/multiplicacao", response_model=ResultadoMultiplicacao, tags=["Calculadora"])
def calculadora_multiplicacao(numeros: NumerosCalculadora):
    if numeros.numero1 == 0 or numeros.numero2 == 0:
        return {
            "resultado": 0,
            "mensagem": "Um dos números é zero, qualquer número multiplicado por zero é igual a zero",
        }
    return {"resultado": numeros.numero1 * numeros.numero2}


@app.post("/v1/calculadora/divisao", response_model=Resultado, tags=["Calculadora"])
def calculadora_divisao(numeros: NumerosCalculadora):
    if numeros.numero2 == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Divisão por zero",
        )
    return {"resultado": numeros.numero1 / numeros.numero2}

# ---------------- Calculadora V2 ----------------
#
# Uma calculadora inteira em UM único endpoint: POST /v2/calculadora
#
# Como ela funciona:
#   1. TOKEN: você não precisa fazer nada aqui. O app inteiro já exige o header
#      "api-token" (veja o "dependencies=[Depends(common_api_token)]" lá em cima,
#      na criação do app). Por isso o /docs já mostra o campo "api-token" em todas
#      as rotas, inclusive nesta. Se o token estiver errado, a API responde 401.
#   2. AÇÃO: você escolhe a operação numa lista (soma, subtração, multiplicação ou
#      divisão). A lista vem do Enum "AcaoCalculadora" logo abaixo.
#   3. NÚMEROS: os dois números vão direto na URL (query string), e NÃO num JSON.
#      Exemplo de chamada:
#        POST http://127.0.0.1:8000/v2/calculadora?acao=soma&numero1=10&numero2=5
#
# Exemplo com curl:
#   curl -X POST "http://127.0.0.1:8000/v2/calculadora?acao=divisao&numero1=10&numero2=4" \
#        -H "api-token: 123"


# Lista de ações que a calculadora aceita.
# Herdar de "str" e de "Enum" faz o FastAPI mostrar um menu de opções no /docs.
# O texto à esquerda é o nome usado no Python, e o texto à direita é o valor
# que vai na URL (ex.: ?acao=soma).
# Quer uma operação nova? Acrescente uma linha aqui e um "elif" na função abaixo.
class AcaoCalculadora(str, Enum):
    soma = "soma"
    subtracao = "subtracao"
    multiplicacao = "multiplicacao"
    divisao = "divisao"


# Formato da resposta: devolve a conta completa, e não só o resultado,
# para ficar fácil conferir o que foi calculado.
class ResultadoCalculadoraV2(BaseModel):
    acao: AcaoCalculadora  # operação que foi feita
    numero1: float  # primeiro número recebido
    numero2: float  # segundo número recebido
    resultado: float  # resultado da conta


@app.post(
    "/v2/calculadora",  # endereço do endpoint
    response_model=ResultadoCalculadoraV2,  # formato da resposta (classe acima)
    summary="Calculadora em um único endpoint",
    description=(
        "Escolha a ação (soma, subtracao, multiplicacao ou divisao) e informe "
        "os dois números. Os números vão na URL, sem JSON."
    ),
    tags=["Calculadora V2"],  # nome do grupo onde o endpoint aparece no /docs
    status_code=status.HTTP_200_OK,
)
def calculadora_v2(acao: AcaoCalculadora, numero1: float, numero2: float):
    # Os parâmetros da função viram os campos do endpoint:
    #   - "acao" é do tipo AcaoCalculadora, então só aceita os valores da lista.
    #   - "numero1" e "numero2" são float: aceitam inteiros (10) e decimais (2.5).
    # Como eles NÃO são uma classe BaseModel, o FastAPI os lê da URL
    # (query string) em vez de esperar um JSON no corpo da requisição.
    logger.info(f"Calculadora V2: {acao.value} com {numero1} e {numero2}")

    # Escolhe a conta de acordo com a ação recebida.
    if acao == AcaoCalculadora.soma:
        resultado = numero1 + numero2

    elif acao == AcaoCalculadora.subtracao:
        resultado = numero1 - numero2

    elif acao == AcaoCalculadora.multiplicacao:
        resultado = numero1 * numero2

    elif acao == AcaoCalculadora.divisao:
        # Não existe divisão por zero. Em vez de deixar o Python dar erro
        # (o que viraria um erro 500), devolvemos um erro 400 com uma mensagem clara.
        if numero2 == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Não é possível dividir por zero",
            )
        resultado = numero1 / numero2

    logger.info(f"Calculadora V2: resultado = {resultado}")

    # O dicionário devolvido precisa ter os mesmos campos de ResultadoCalculadoraV2.
    return {
        "acao": acao,
        "numero1": numero1,
        "numero2": numero2,
        "resultado": resultado,
    }
