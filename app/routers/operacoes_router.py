"""Rotas de operações matemáticas. Prefixo: /operacoes (definido em app/main.py)."""

from enum import Enum

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.models import (
    Numeros,
    NumerosCalculadora,
    Resultado,
    ResultadoDivisao,
    ResultadoMultiplicacao,
    TipoOperacao,
)
from app.utils import logger

router = APIRouter()


# ---------------- Soma (3 formatos de entrada) ----------------
# Formato 1: números no caminho da URL. Ex.: /operacoes/v1/soma/10/20
@router.post(
    "/v1/soma/{numero1}/{numero2}",
    response_model=Resultado,
    summary="Soma (números no caminho da URL)",
    description="Soma dois inteiros enviados no caminho. Obsoleta: use /v2/soma ou /v3/soma.",
    status_code=status.HTTP_200_OK,
    deprecated=True,
)
def soma(numero1: int, numero2: int):
    total = numero1 + numero2
    return {"resultado": total}


# Formato 2: números na query string. Ex.: /operacoes/v2/soma?numero1=10&numero2=20
@router.post(
    "/v2/soma",
    summary="Soma (números na query string)",
    description="Soma dois inteiros enviados como parâmetros da URL.",
    status_code=status.HTTP_200_OK,
)
def soma_formato2(numero1: int, numero2: int) -> Resultado:
    total = numero1 + numero2
    logger.info(f"Resultado da soma (formato 2): {total}")
    return {"resultado": total}


# Formato 3: números no corpo da requisição (JSON).
@router.post(
    "/v3/soma",
    response_model=Resultado,
    summary="Soma (números no corpo JSON)",
    description="Soma dois inteiros enviados no corpo da requisição.",
    status_code=status.HTTP_200_OK,
)
def soma_formato3(numeros: Numeros):
    total = numeros.numero1 + numeros.numero2
    logger.info(f"Resultado da soma (formato 3): {total}")
    return {"resultado": total}


# ---------------- Divisão e operação genérica ----------------
@router.post(
    "/v1/divisao",
    response_model=ResultadoDivisao,
    summary="Divisão",
    description="Divide numero1 por numero2. Erro 400 se numero2 for zero.",
    status_code=status.HTTP_200_OK,
)
def divisao(numeros: Numeros):
    if numeros.numero2 == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Divisão por zero"
        )
    logger.info(f"Resultado da divisão: {numeros.numero1 / numeros.numero2}")
    return {"resultado": numeros.numero1 / numeros.numero2}


@router.post(
    "/v1/operacao_matematica",
    response_model=ResultadoDivisao,
    summary="Operação escolhida por parâmetro",
    description=(
        "Executa a operação informada em `operacao` (soma, subtracao, multiplicacao "
        "ou divisao) sobre os números do corpo JSON. Erro 400 em divisão por zero."
    ),
    status_code=status.HTTP_200_OK,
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


# ---------------- Calculadora (uma rota por operação, aceita decimais) ----------------
@router.post(
    "/calculadora/soma",
    response_model=Resultado,
    summary="Calculadora: soma",
    description="Soma dois números (aceita decimais) enviados no corpo JSON.",
)
def calculadora_soma(numeros: NumerosCalculadora):
    return {"resultado": numeros.numero1 + numeros.numero2}


@router.post(
    "/v1/calculadora/subtracao",
    response_model=Resultado,
    summary="Calculadora: subtração",
    description="Subtrai numero2 de numero1.",
)
def calculadora_subtracao(numeros: NumerosCalculadora):
    return {"resultado": numeros.numero1 - numeros.numero2}


@router.post(
    "/v1/calculadora/multiplicacao",
    response_model=ResultadoMultiplicacao,
    summary="Calculadora: multiplicação",
    description="Multiplica os dois números. Se um deles for zero, devolve também uma `mensagem`.",
)
def calculadora_multiplicacao(numeros: NumerosCalculadora):
    if numeros.numero1 == 0 or numeros.numero2 == 0:
        return {
            "resultado": 0,
            "mensagem": "Um dos números é zero, qualquer número multiplicado por zero é igual a zero",
        }
    return {"resultado": numeros.numero1 * numeros.numero2}


@router.post(
    "/v1/calculadora/divisao",
    response_model=Resultado,
    summary="Calculadora: divisão",
    description="Divide numero1 por numero2. Erro 400 se numero2 for zero.",
)
def calculadora_divisao(numeros: NumerosCalculadora):
    if numeros.numero2 == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Divisão por zero",
        )
    return {"resultado": numeros.numero1 / numeros.numero2}


# ---------------- Calculadora V2 (todas as operações em uma rota) ----------------
class AcaoCalculadora(str, Enum):
    """Operações aceitas por /v2/calculadora. Herdar de str faz o /docs mostrar uma lista."""

    soma = "soma"
    subtracao = "subtracao"
    multiplicacao = "multiplicacao"
    divisao = "divisao"


class ResultadoCalculadoraV2(BaseModel):
    """Resposta com a conta completa, para facilitar a conferência."""

    acao: AcaoCalculadora = Field(description="Operação realizada")
    numero1: float = Field(description="Primeiro número recebido")
    numero2: float = Field(description="Segundo número recebido")
    resultado: float = Field(description="Resultado da conta")


@router.post(
    "/v2/calculadora",
    response_model=ResultadoCalculadoraV2,
    summary="Calculadora em uma única rota",
    description=(
        "Escolha a `acao` (soma, subtracao, multiplicacao ou divisao) e informe os dois "
        "números na query string, sem JSON. Erro 400 em divisão por zero."
    ),
    status_code=status.HTTP_200_OK,
)
def calculadora_v2(acao: AcaoCalculadora, numero1: float, numero2: float):
    # Parâmetros simples (não BaseModel) são lidos da query string.
    logger.info(f"Calculadora: {acao.value} com {numero1} e {numero2}")

    if acao == AcaoCalculadora.soma:
        resultado = numero1 + numero2
    elif acao == AcaoCalculadora.subtracao:
        resultado = numero1 - numero2
    elif acao == AcaoCalculadora.multiplicacao:
        resultado = numero1 * numero2
    elif acao == AcaoCalculadora.divisao:
        # Responde 400 em vez de deixar o Python gerar um erro 500.
        if numero2 == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Não é possível dividir por zero",
            )
        resultado = numero1 / numero2

    logger.info(f"Calculadora: resultado = {resultado}")

    return {
        "acao": acao,
        "numero1": numero1,
        "numero2": numero2,
        "resultado": resultado,
    }
