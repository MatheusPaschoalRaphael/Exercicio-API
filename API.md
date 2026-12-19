# Documentação da API

URL base: `http://127.0.0.1:8000` · Documentação interativa: `/docs`

## Autenticação

Todas as rotas exigem o header `api-token`, com o valor de `API_TOKEN` no `.env` (padrão da aula: `123`).

| Situação | Resposta |
|---|---|
| Header ausente | `422` (`Field required`) |
| Token errado | `401` (`Token inválido`) |

## Erros comuns

| Código | Quando |
|---|---|
| `400` | Divisão por zero |
| `401` | Token inválido |
| `422` | Parâmetro faltando ou com tipo errado (ex.: texto no lugar de número) |
| `500` | `GROQ_API_KEY` não configurada (só rotas de IA) |
| `502` | Falha na Groq: chave inválida, sem internet, limite de uso ou resposta vazia (só rotas de IA) |

Os erros vêm no formato `{"detail": "mensagem"}`.

---

## IA (`/ia`)

### `POST /ia/gerar_historia/v1`

Gera uma história sobre o tema informado, usando o modelo `openai/gpt-oss-20b` na Groq.

Corpo (JSON):

```json
{ "tema": "um gato astronauta" }
```

Resposta `200`:

```json
{ "historia": "Texto da história..." }
```

---

## Operações (`/operacoes`)

### Resumo

| Rota | Entrada | Números | Operação |
|---|---|---|---|
| `POST /operacoes/v1/soma/{numero1}/{numero2}` | caminho da URL | inteiros | soma (obsoleta) |
| `POST /operacoes/v2/soma` | query string | inteiros | soma |
| `POST /operacoes/v3/soma` | corpo JSON | inteiros | soma |
| `POST /operacoes/v1/divisao` | corpo JSON | inteiros | divisão |
| `POST /operacoes/v1/operacao_matematica` | corpo JSON + `operacao` na query | inteiros | a escolhida |
| `POST /operacoes/calculadora/soma` | corpo JSON | decimais | soma |
| `POST /operacoes/v1/calculadora/subtracao` | corpo JSON | decimais | subtração |
| `POST /operacoes/v1/calculadora/multiplicacao` | corpo JSON | decimais | multiplicação |
| `POST /operacoes/v1/calculadora/divisao` | corpo JSON | decimais | divisão |
| `POST /operacoes/v2/calculadora` | query string | decimais | a escolhida |

As rotas de soma, subtração e divisão respondem `{"resultado": <número>}`.

### Formatos de entrada

**Caminho da URL** (`/v1/soma`):

```
POST /operacoes/v1/soma/10/20
```

**Query string** (`/v2/soma`):

```
POST /operacoes/v2/soma?numero1=10&numero2=20
```

**Corpo JSON** (`/v3/soma`, `/v1/divisao`, rotas `/calculadora/...`):

```json
{ "numero1": 10, "numero2": 4 }
```

### `POST /operacoes/v1/operacao_matematica`

Executa a operação indicada em `operacao` sobre os números do corpo JSON.

- `operacao` (query): `soma`, `subtracao`, `multiplicacao` ou `divisao`
- Corpo: `{"numero1": 10, "numero2": 4}`

```
POST /operacoes/v1/operacao_matematica?operacao=divisao
```

Resposta `200`: `{"resultado": 2.5}` · `400` se dividir por zero.

### `POST /operacoes/v1/calculadora/multiplicacao`

Igual às outras rotas da calculadora. Se um dos números for zero, a resposta inclui uma `mensagem`:

```json
{
  "resultado": 0,
  "mensagem": "Um dos números é zero, qualquer número multiplicado por zero é igual a zero"
}
```

### `POST /operacoes/v2/calculadora`

Faz todas as operações em uma única rota. Os parâmetros vão na query string, sem JSON.

| Parâmetro | Tipo | Valores |
|---|---|---|
| `acao` | texto | `soma`, `subtracao`, `multiplicacao`, `divisao` |
| `numero1` | decimal | qualquer número |
| `numero2` | decimal | qualquer número (diferente de zero na divisão) |

```
POST /operacoes/v2/calculadora?acao=divisao&numero1=10&numero2=4
```

Resposta `200`:

```json
{ "acao": "divisao", "numero1": 10.0, "numero2": 4.0, "resultado": 2.5 }
```

`400` se dividir por zero.

---

## Exemplos com curl

```bash
# Query string
curl -X POST "http://127.0.0.1:8000/operacoes/v2/calculadora?acao=soma&numero1=10&numero2=5" \
  -H "api-token: 123"

# Corpo JSON
curl -X POST "http://127.0.0.1:8000/operacoes/v1/operacao_matematica?operacao=soma" \
  -H "api-token: 123" \
  -H "Content-Type: application/json" \
  -d '{"numero1": 10, "numero2": 4}'

# IA
curl -X POST "http://127.0.0.1:8000/ia/gerar_historia/v1" \
  -H "api-token: 123" \
  -H "Content-Type: application/json" \
  -d '{"tema": "um gato astronauta"}'
```
