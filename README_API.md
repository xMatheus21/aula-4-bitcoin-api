# API Bitcoin Price Forecaster

Esta API serve o modelo registrado no MLflow para prever o `PriceUSD` do próximo dia.

Ela usa FastAPI e autenticação simples por cabeçalho `X-API-Key`.

Esta pasta vira o repositório:

```text
aula-4-bitcoin-api
```

Existem dois usos:

| Uso | Onde rodar comandos |
|---|---|
| Aula local com o kit completo | raiz de `4_Ciclo_Vida_MLOps_Bitcoin`. |
| API como repo separado | dentro de `02_api_bitcoin/`, que vira a raiz do repo. |

## Endpoints

| Método | Rota | Uso |
|---|---|---|
| `GET` | `/health` | Verificar se a API está ativa. |
| `GET` | `/model-info` | Ver modelo, alias e colunas esperadas. |
| `POST` | `/predict` | Enviar uma linha de features e receber a previsão. |

## Variáveis De Ambiente

| Variável | Exemplo Local | Uso |
|---|---|---|
| `API_KEY` | `aula4-local-key` | Chave exigida no cabeçalho `X-API-Key`. |
| `MLFLOW_TRACKING_URI` | `sqlite:///runtime/mlflow.db` | Endereço do MLflow local ou remoto. Use este exemplo quando o terminal estiver na raiz da aula. |
| `MODEL_NAME` | `bitcoin_price_forecaster` | Nome do modelo registrado. |
| `MODEL_ALIAS` | `homol` | Alias do modelo no MLflow. |
| `MODEL_SOURCE` | `mlflow` | Use `dummy` apenas para teste local de contrato. |
| `FEATURE_COLUMNS_PATH` | `runtime/artifacts/feature_columns.json` | Arquivo com as colunas exigidas. Use este exemplo quando o terminal estiver na raiz da aula. |

## Antes De Rodar Em Modo Real

Execute primeiro:

```text
01_treinamento_pipeline_bitcoin_mlflow.ipynb
```

Esse notebook cria:

- `runtime/mlflow.db`;
- `runtime/mlruns/`;
- `runtime/artifacts/sample_payload.json`;
- `runtime/artifacts/feature_columns.json`;
- o modelo `bitcoin_price_forecaster`;
- o alias `homol`.

Sem isso, a API não consegue carregar `models:/bitcoin_price_forecaster@homol`.

## Instalar Dependências

Se você já criou o ambiente pelo roteiro principal, esta etapa já foi feita.

Se estiver na raiz da aula, rode:

```powershell
pip install -r 02_api_bitcoin/requirements.txt
```

Se estiver dentro do repo separado da API, rode:

```powershell
pip install -r requirements.txt
```

## Configurar A API Em Modo Real

Defina a chave local usada nas requisições.

```powershell
$env:API_KEY="aula4-local-key"
```

Aponte a API para o MLflow local gerado pelo notebook de treino.

```powershell
$env:MLFLOW_TRACKING_URI="sqlite:///runtime/mlflow.db"
```

Defina o nome do modelo registrado.

```powershell
$env:MODEL_NAME="bitcoin_price_forecaster"
```

Defina o alias que a API deve carregar.

```powershell
$env:MODEL_ALIAS="homol"
```

Garanta que a API use MLflow, não o modo de teste.

```powershell
$env:MODEL_SOURCE="mlflow"
```

Informe o arquivo com as colunas esperadas.

Se estiver na raiz da aula, use:

```powershell
$env:FEATURE_COLUMNS_PATH="runtime/artifacts/feature_columns.json"
```

Se estiver no repo separado da API, deixe essa variável sem valor.

A API tentará usar as colunas salvas no metadata do modelo MLflow.

## Subir A API Na Porta 8000

Na raiz da aula, rode:

```powershell
python -m uvicorn api.main:app --app-dir 02_api_bitcoin --reload --host 127.0.0.1 --port 8000
```

No repo separado da API, rode:

```powershell
python -m uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

Abra a documentação interativa:

```text
http://127.0.0.1:8000/docs
```

## Se A Porta 8000 Estiver Ocupada

Pare o servidor com `CTRL+C`.

Depois rode na porta `8001`.

Na raiz da aula:

```powershell
python -m uvicorn api.main:app --app-dir 02_api_bitcoin --reload --host 127.0.0.1 --port 8001
```

No repo separado da API:

```powershell
python -m uvicorn api.main:app --reload --host 127.0.0.1 --port 8001
```

Abra:

```text
http://127.0.0.1:8001/docs
```

Se usar `8001`, ajuste o notebook `04_consumo_api_homologacao.ipynb` para:

```text
http://127.0.0.1:8001
```

## Testar Com `/health`

Em outro terminal, teste se a API está ativa.

```powershell
Invoke-RestMethod -Method Get -Uri "http://127.0.0.1:8000/health"
```

Se estiver usando porta `8001`, rode:

```powershell
Invoke-RestMethod -Method Get -Uri "http://127.0.0.1:8001/health"
```

## Testar Uma Predição

Crie o cabeçalho com a chave local.

```powershell
$headers = @{"X-API-Key" = "aula4-local-key"}
```

Leia o payload gerado pelo notebook de treino.

```powershell
$body = Get-Content .\runtime\artifacts\sample_payload.json -Raw
```

Envie a requisição para a porta `8000`.

```powershell
Invoke-RestMethod -Method Post `
  -Uri "http://127.0.0.1:8000/predict" `
  -Headers $headers `
  -ContentType "application/json" `
  -Body $body
```

Se estiver usando porta `8001`, altere apenas a URL.

```powershell
Invoke-RestMethod -Method Post `
  -Uri "http://127.0.0.1:8001/predict" `
  -Headers $headers `
  -ContentType "application/json" `
  -Body $body
```

## Modo De Teste Sem MLflow

Use este modo quando quiser testar a API antes de treinar o modelo.

Ele valida rotas, autenticação e contrato do payload.

Defina a chave.

```powershell
$env:API_KEY="test-key"
```

Ative o modo `dummy`.

```powershell
$env:MODEL_SOURCE="dummy"
```

Suba a API.

Na raiz da aula:

```powershell
python -m uvicorn api.main:app --app-dir 02_api_bitcoin --reload --host 127.0.0.1 --port 8000
```

No repo separado da API:

```powershell
python -m uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

Não use `MODEL_SOURCE=dummy` em homologação ou produção.

## Testes Automatizados

Na raiz da aula, rode:

```powershell
python -m pytest 02_api_bitcoin/tests
```

No repo separado da API, rode:

```powershell
python -m pytest tests
```

Resultado esperado:

```text
4 passed
```

## Build Docker Local Opcional

Os alunos não precisam rodar Docker na faculdade.

Esta etapa é opcional para o professor, em máquina com Docker Desktop instalado.

Entre na pasta da API.

```powershell
cd 02_api_bitcoin
```

Construa a imagem.

```powershell
docker build -t api-bitcoin-aula4 .
```

Rode o container em modo `dummy`.

```powershell
docker run --rm -p 8000:8000 `
  -e API_KEY="test-key" `
  -e MODEL_SOURCE="dummy" `
  -e MODEL_NAME="bitcoin_price_forecaster" `
  -e MODEL_ALIAS="homol" `
  api-bitcoin-aula4
```

Volte para a raiz da aula.

```powershell
cd ..
```

No Railway, o Docker será executado em nuvem.

Para o repo separado `aula-4-bitcoin-api`, o `Dockerfile` fica na raiz.

Não configure subpasta como root do serviço.

Use o próprio repositório como root.

```text
aula-4-bitcoin-api
```
