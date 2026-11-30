# Primeiros passos

Este guia mostra como rodar o SentIA na sua máquina, do clone até o painel aberto no navegador. Os comandos valem para a branch `developer`.

!!! abstract "Resumo"
    1. Instale Git, Python 3.11 e `uv`.
    2. Clone o repositório e rode `uv sync --locked`.
    3. Copie `.env.example` para `.env`.
    4. Para só ver o painel, rode no **modo demonstração** (`mock`): não precisa de banco nem de chave.
    5. Para usar dados reais, suba o **MongoDB**, a **API** e conecte o painel a ela.

## Pré-requisitos

| Ferramenta | Versão | Para quê | Como instalar |
|---|---|---|---|
| Git | qualquer recente | Clonar o repositório | [git-scm.com](https://git-scm.com/downloads) |
| Python | 3.11 (está em `.python-version`) | Linguagem do projeto | O `uv` baixa sozinho se faltar |
| uv | recente | Gerenciar ambiente e dependências | [docs.astral.sh/uv](https://docs.astral.sh/uv/getting-started/installation/) |
| MongoDB | 7 | Guardar textos e análises (só no modo `api`) | [mongodb.com](https://www.mongodb.com/try/download/community) ou MongoDB Atlas |
| GPU (opcional) | NVIDIA com CUDA | Acelerar o BERTweet | Ver [Classificador real](#5-opcional-classificador-real-bertweet) |

Para instalar o `uv`:

=== "Linux / macOS"

    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

=== "Windows (PowerShell)"

    ```powershell
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    ```

## 1. Clonar e instalar

```bash
git clone https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov.git
cd 2026.2-T03-Liskov
git switch developer
uv sync --locked
```

Depois crie o arquivo de configuração local:

=== "Linux / macOS"

    ```bash
    cp -n .env.example .env
    ```

    Quem tem `make` pode fazer tudo de uma vez com `make setup`.

=== "Windows (PowerShell)"

    ```powershell
    if (-not (Test-Path .env)) { Copy-Item .env.example .env }
    ```

!!! warning "Não versione o `.env`"
    Ele guarda senhas e chaves. O `.gitignore` já o ignora; nunca coloque credenciais reais no `.env.example`.

## 2. Ver o painel em modo demonstração

O modo `mock` mostra o painel com 17 análises fictícias. Não precisa de MongoDB, API nem chave do X.

=== "Linux / macOS"

    ```bash
    SENTIA_FONTE_DADOS=mock uv run streamlit run src/apresentacao/app.py
    ```

=== "Windows (PowerShell)"

    ```powershell
    $env:SENTIA_FONTE_DADOS = "mock"
    uv run streamlit run src/apresentacao/app.py
    ```

Abra **<http://localhost:8501>**. No modo demonstração, a área do Administrador aceita o usuário `admin` e a senha `senha-de-exemplo`, que só existem no mock.

`SENTIA_MOCK_CENARIO` troca o cenário da demonstração: `normal` (padrão), `vazio` ou `erro`.

## 3. Subir o MongoDB

Para usar dados reais, o painel fala com a API e a API fala com o MongoDB. Inicie uma instância e confira a URI no `.env`:

```dotenv
MONGODB_URI=mongodb://localhost:27017/sentia
```

Se você tem Docker, o jeito mais rápido é:

```bash
docker run -d --name sentia-mongo -p 27017:27017 mongo:7
```

Também funciona com um cluster do MongoDB Atlas: troque a URI pela `mongodb+srv://...` do cluster.

## 4. Configurar e iniciar a API

**a. Crie o acesso do Administrador.** Defina o usuário no `.env` e gere o hash da senha. O comando pede a senha no terminal; ela nunca fica salva em texto puro.

```bash
uv run python -m src.servico.autenticacao
```

Copie o valor impresso para o `.env`:

```dotenv
SENTIA_ADMIN_USUARIO=seu_usuario
SENTIA_ADMIN_SENHA_HASH=<valor impresso pelo comando>
```

**b. Inicie a API** (deixe este terminal aberto):

```bash
uv run uvicorn src.servico.main:app --host 127.0.0.1 --port 8000 --reload
```

Confira em **<http://127.0.0.1:8000/health>**. A documentação interativa das rotas fica em **<http://127.0.0.1:8000/docs>**.

**c. Conecte o painel à API** em outro terminal:

=== "Linux / macOS"

    ```bash
    SENTIA_FONTE_DADOS=api SENTIA_API_URL=http://127.0.0.1:8000 \
      uv run streamlit run src/apresentacao/app.py
    ```

=== "Windows (PowerShell)"

    ```powershell
    $env:SENTIA_FONTE_DADOS = "api"
    $env:SENTIA_API_URL = "http://127.0.0.1:8000"
    uv run streamlit run src/apresentacao/app.py
    ```

Pronto: o painel em <http://localhost:8501> agora mostra os dados do banco. Pela área do Administrador você importa um CSV e vê os textos classificados.

## 5. (Opcional) Classificador real BERTweet

Sem este passo, o projeto roda com um classificador simulado. Para classificar de verdade com o `pysentimiento/bertweet-pt-sentiment`:

```bash
uv sync --locked --group ml
uv run --no-sync python scripts/configurar_pytorch.py
```

O script escolhe a versão do PyTorch adequada ao seu hardware e roda um diagnóstico no final. O primeiro uso baixa o modelo, o que pode demorar.

Para usar a GPU, ajuste o `.env`:

```dotenv
SENTIA_DISPOSITIVO=cuda   # cpu (padrão), cuda, auto, xpu ou mps
SENTIA_GPU_INDEX=0
```

| Hardware | Situação |
|---|---|
| CPU | Validado com inferência real |
| NVIDIA (CUDA) | Validado com inferência real |
| AMD (ROCm) | Suportado pela interface `torch.cuda`; instalação manual |
| Intel (XPU) e Apple (MPS) | Experimental, coberto só por testes simulados |

!!! tip "Depois de instalar um PyTorch para GPU"
    Use `uv run --no-sync` no lugar de `uv run`; senão o `uv` reinstala a versão padrão do PyTorch. Para checar a GPU: `uv run --no-sync python scripts/diagnosticar_gpu.py`.

## 6. Rodar os testes

```bash
uv run pytest --cov=src -q          # suíte completa com cobertura
uv run ruff check --isolated --select F,E9 .
uv lock --check
```

Com `make`, `make check` roda as mesmas verificações da CI. Os testes que precisam de MongoDB são pulados se `MONGODB_URI_TESTE` não estiver acessível.

## Variáveis de ambiente

| Variável | Para quê | Padrão |
|---|---|---|
| `SENTIA_FONTE_DADOS` | Origem dos dados do painel: `mock` ou `api` | `mock` |
| `SENTIA_MOCK_CENARIO` | Cenário da demonstração: `normal`, `vazio` ou `erro` | `normal` |
| `SENTIA_API_URL` | Endereço da API usado pelo painel | `http://localhost:8000` |
| `MONGODB_URI` | Conexão com o MongoDB | `mongodb://localhost:27017/sentia` |
| `SENTIA_ADMIN_USUARIO` / `SENTIA_ADMIN_SENHA_HASH` | Acesso do Administrador (sem eles, as rotas de administração respondem 503) | — |
| `SENTIA_LIMITE_BUSCAS_X_DIA` | Buscas no X por dia, somando todos os usuários | `15` |
| `XFETCH_API_KEY` | Chave do XFetch para buscar no X; **gasta créditos** | — |
| `SENTIA_DISPOSITIVO` / `SENTIA_GPU_INDEX` | Dispositivo de inferência do BERTweet | `cpu` / `0` |

A lista completa está no [`.env.example`](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/.env.example).

## Problemas comuns

??? question "`uv: command not found` depois de instalar"
    Feche e abra o terminal para recarregar o `PATH`.

??? question "A área do Administrador responde 503"
    Faltam `SENTIA_ADMIN_USUARIO` e `SENTIA_ADMIN_SENHA_HASH` no `.env`. Gere o hash (passo 4a) e reinicie a API.

??? question "O painel não carrega dados no modo `api`"
    Confira se a API responde em `/health`, se `SENTIA_API_URL` aponta para ela e se o MongoDB está no ar.

??? question "A GPU não é usada"
    Rode `scripts/diagnosticar_gpu.py`, confira `SENTIA_DISPOSITIVO` e lembre de usar `uv run --no-sync`.

## Para saber mais

- [README do projeto](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/README.md)
- [Configuração do MongoDB](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/mongodb_setup.md)
- [Contrato API ↔ painel](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/frontend/CONTRATO-API.md)
- [Implantação em nuvem](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/deploy/WALKTHROUGH_DEPLOY.md)
