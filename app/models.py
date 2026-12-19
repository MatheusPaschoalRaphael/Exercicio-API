"""Modelos de entrada e saída das rotas (validados pelo Pydantic e exibidos no /docs)."""

from enum import Enum

from pydantic import BaseModel, Field


# ---------------- Operações matemáticas ----------------
class Numeros(BaseModel):
    """Par de números inteiros enviado no corpo (JSON)."""

    numero1: int = Field(description="Primeiro número", examples=[10])
    numero2: int = Field(description="Segundo número", examples=[4])


class Resultado(BaseModel):
    """Resultado de uma operação."""

    resultado: float = Field(description="Resultado da conta", examples=[14])


class ResultadoDivisao(BaseModel):
    """Resultado de uma divisão ou da rota operacao_matematica."""

    resultado: float = Field(description="Resultado da conta", examples=[2.5])


class TipoOperacao(str, Enum):
    """Operações aceitas por /operacao_matematica (aparece como lista no /docs)."""

    soma = "soma"
    subtracao = "subtracao"
    multiplicacao = "multiplicacao"
    divisao = "divisao"


# ---------------- Calculadora ----------------
class NumerosCalculadora(BaseModel):
    """Par de números (aceita decimais) enviado no corpo (JSON)."""

    numero1: float = Field(description="Primeiro número", examples=[10])
    numero2: float = Field(description="Segundo número", examples=[2.5])


class ResultadoMultiplicacao(BaseModel):
    """Resultado da multiplicação, com aviso opcional quando um dos números é zero."""

    resultado: float = Field(description="Resultado da conta", examples=[25])
    mensagem: str | None = Field(
        default=None, description="Aviso exibido só quando um dos números é zero"
    )


# ---------------- IA ----------------
class HistoriaInput(BaseModel):
    """Tema da história a ser gerada."""

    tema: str = Field(description="Assunto da história", examples=["um gato astronauta"])


class HistoriaOutput(BaseModel):
    """História gerada pelo modelo de IA."""

    historia: str = Field(description="Texto completo da história")
