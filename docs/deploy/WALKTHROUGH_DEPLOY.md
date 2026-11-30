# Walkthrough de Implantação em Nuvem — SentIA

Guia técnico completo e reproduzível para publicação do **SentIA** em nuvem, cobrindo a arquitetura distribuída adotada, a justificativa das plataformas escolhidas, o passo a passo de configuração por camada e o roteiro de validação ponta a ponta (referência: Issue `#62` — `[Infra] Publicar o painel e a API na web`).

> **Regra de segurança:** nenhuma credencial real (`MONGODB_URI`, senhas, `SENTIA_ADMIN_SENHA_HASH`, `XFETCH_API_KEY` ou tokens pessoais) deve ser versionada no repositório. Todos os exemplos abaixo utilizam placeholders genéricos (como `<MONGODB_URI>`, `<HASH_SCRYPT>` e `<XFETCH_API_KEY>`).

---

## 1. Visão Geral da Arquitetura em Nuvem e Plataformas Utilizadas

Em produção, o SentIA opera separado em **três nós distribuídos** que se comunicam via **HTTPS/REST (JSON)** entre frontend e backend, e via **TCP/IP (TLS / `mongodb+srv`)** entre backend e banco de dados. O painel web nunca acessa o banco de dados diretamente nem executa inferência de Machine Learning.

```mermaid
flowchart LR
    U["Usuário / Administrador<br/>(Navegador)"] -- "HTTPS" --> FE["Frontend<br/>Streamlit Community Cloud<br/>(src/apresentacao/app.py)"]
    FE -- "HTTPS / REST (JSON)" --> API["Backend + Inferência IA<br/>Railway (Docker · Porta 7860)<br/>FastAPI + Uvicorn + BERTweet CPU"]
    API -- "TCP/IP + TLS (mongodb+srv)" --> DB[("Persistência<br/>MongoDB Atlas (M0)<br/>AWS sa-east-1 · DB sentia")]
    API -. "HTTPS (Opcional)" .-> XF["XFetch API<br/>(Coleta externa)"]
```

### Decisões Técnicas e Plataformas Escolhidas

| Camada | Plataforma | Especificação / Papel | Justificativa da Escolha |
|---|---|---|---|
| **Persistência (Banco de Dados)** | **MongoDB Atlas** | Cluster compartilhado gratuito (`M0`), região AWS São Paulo (`sa-east-1`), banco `sentia` com as 4 coleções oficiais (`analises`, `registros`, `datasets`, `pesquisas`). | Compatível nativamente com o `PyMongo` já adotado no projeto, sem custo no tier `M0`, baixa latência para usuários no Brasil (`sa-east-1`), TLS obrigatório por padrão e controle granular de usuários (*Database Access*) e rede (*Network Access*). |
| **Backend e Inferência de IA (API REST + BERTweet)** | **Railway** | Contêiner Docker (`python:3.11-slim` + `uv` + PyTorch CPU-only + `pysentimiento/bertweet-pt-sentiment`, revisão fixa `726612815d49447cbfe3f55bbfc2993c1f5fad10`), servido pelo Uvicorn na porta `7860`. Plano **Hobby** (até **8 GB de RAM**) com trava de gasto em **US$ 5**. | O carregamento do PyTorch aliado aos pesos do modelo BERTweet em memória exige entre **1,2 GB e 1,8 GB de RAM**. Plataformas gratuitas limitadas a 512 MB ou 1 GB (como Render Free ou Railway Trial) encerram o processo com *Out of Memory (OOM)* durante a primeira inferência; já o Hugging Face Spaces exige hardware pago para manter contêineres Docker com memória e disponibilidade equivalentes. O Railway Hobby permite escalar até 8 GB sob demanda com *Hard Usage Limit* configurável para proteção de orçamento. |
| **Frontend (Dashboard e Administração)** | **Streamlit Community Cloud** | Aplicativo conectado diretamente ao repositório GitHub (branch `developer`, entrada `src/apresentacao/app.py`), publicado com domínio HTTPS gratuito. | Hospedagem nativa e gratuita para aplicações Streamlit com deploy contínuo a partir do GitHub, suporte nativo a *Secrets* em TOML e desacoplamento total da camada de dados (comunicação exclusiva via API REST com o Railway). |

---

## 2. Passo a Passo Detalhado da Implantação por Camada

### Etapa A — Provisionamento do MongoDB Atlas

1. **Criar o cluster:**
   - Acesse [cloud.mongodb.com](https://cloud.mongodb.com/) e crie um projeto para o SentIA.
   - Provisione um cluster gratuito **M0 (Shared)**, nomeado `SentIA`, escolhendo o provedor **AWS** na região **São Paulo (`sa-east-1`)**.
   - Caso o cluster seja criado com dados de exemplo (`sample_mflix`), remova o banco de demonstração em **Browse Collections** para manter o espaço do tier `M0` reservado exclusivamente ao banco `sentia`.

2. **Configurar controle de acesso (*Database Access*):**
   - No menu lateral, acesse **Security → Database Access → Add New Database User**.
   - Crie um usuário dedicado para a aplicação (autenticação por *Password*, sem reutilizar credenciais pessoais).
   - Atribua a permissão **Read and write to any database** (ou escopo equivalente restrito ao banco `sentia`).

3. **Liberar acesso de rede (*Network Access*):**
   - Acesse **Security → Network Access → Add IP Address**.
   - Adicione a regra `0.0.0.0/0` (*Allow Access from Anywhere*) com descrição identificando o uso pela API no Railway.
   - **Motivo:** os contêineres do Railway utilizam IPs de saída dinâmicos no plano Hobby; a segurança de acesso é garantida pelo TLS obrigatório e pelas credenciais do usuário dedicado.

4. **Obter a string de conexão (`MONGODB_URI`):**
   - Em **Database → Connect → Drivers**, copie a URI `mongodb+srv://...` e garanta que o nome do banco `/sentia` conste explicitamente no caminho:

   ```text
   mongodb+srv://<USUARIO_ATLAS>:<SENHA_ATLAS>@<CLUSTER_ATLAS>.mongodb.net/sentia?retryWrites=true&w=majority
   ```

5. **Coleções gerenciadas automaticamente pela API:**
   - Ao conectar e receber as primeiras operações, o backend cria os índices e popula automaticamente as **4 coleções oficiais** do banco `sentia`:
     - `analises` — resultados de classificação de sentimento e probabilidades;
     - `registros` — textos normalizados e metadados de origem;
     - `datasets` — metadados e estatísticas de importação de arquivos CSV;
     - `pesquisas` — histórico de pesquisas e coletas realizadas.

---

### Etapa B — Empacotamento Docker e Deploy da API no Railway

#### 1. Estrutura do `Dockerfile` e `.dockerignore`

Na raiz do repositório, o [Dockerfile](../../Dockerfile) e o [.dockerignore](../../.dockerignore) empacotam exclusivamente o backend FastAPI e o pipeline de inferência em CPU:

- **Imagem base:** `python:3.11-slim` (alinhada ao `.python-version`).
- **Gerenciador de pacotes:** `uv` copiado da imagem oficial `ghcr.io/astral-sh/uv:latest`.
- **Otimização de tamanho (PyTorch CPU-only):** o `uv.lock` do repositório inclui o `torch` padrão do PyPI (que traz dependências CUDA de ~2,5 GB para uso local com GPU). Para evitar baixar bibliotecas NVIDIA/CUDA desnecessárias em um contêiner CPU-only, o `Dockerfile`:
  1. Copia primeiro `pyproject.toml`, `uv.lock` e `.python-version` (aproveitando cache de camadas do Docker);
  2. Cria o ambiente virtual em `/app/.venv` e instala o PyTorch CPU-only via `--index-url https://download.pytorch.org/whl/cpu`;
  3. Exporta todas as demais dependências travadas no `uv.lock` com o grupo opcional `ml` (`pysentimiento==0.7.3` e dependências, excluindo `torch` via `--prune torch`) e as instala sem sobrescrever o PyTorch CPU-only.
- **Segurança e runtime:**
  - Executa com usuário não-root (`user`, UID `1000`);
  - Define `HF_HOME=/tmp/huggingface` (cache gravável para download do modelo `pysentimiento/bertweet-pt-sentiment` na revisão `726612815d49447cbfe3f55bbfc2993c1f5fad10`) e `SENTIA_DISPOSITIVO=cpu`;
  - Expõe a porta `7860` e inicia o servidor com:

  ```bash
  uv run --no-sync uvicorn src.servico.main:app --host 0.0.0.0 --port 7860
  ```

- **Proteção de contexto (`.dockerignore`):** bloqueia o envio de `.env`, `.env.*`, `.git`, `.venv*`, `docs/`, `tests/`, `Datasets/`, `models/` e arquivos temporários para a imagem Docker.

#### 2. Criação do serviço no Railway

1. Acesse [railway.app](https://railway.app/), clique em **New Project → Deploy from GitHub repo** e conecte o repositório do projeto.
2. Em **Settings → Source**, selecione a branch **`developer`**. O Railway detectará automaticamente o `Dockerfile` na raiz e executará o build da imagem.
3. **Configurar plano e trava de orçamento:**
   - Ative o plano **Hobby** (necessário para liberar acima de 1 GB de RAM — até 8 GB — e evitar *OOM* ao carregar o BERTweet).
   - Em **Account / Workspace Settings → Billing → Usage Limits**, configure o **Hard Usage Limit** em **US$ 5** para impedir cobranças inesperadas.
4. **Gerar o hash da senha administrativa localmente:**
   - Antes de preencher as variáveis no Railway, gere o hash `scrypt` da senha administrativa no terminal local (a senha não é exibida e nunca deve ser salva em texto puro):

   ```bash
   uv run python -m src.servico.autenticacao
   ```

5. **Configurar as 9 variáveis de ambiente na aba *Variables*:**
   - Adicione cada variável abaixo na aba **Variables** do serviço no Railway:
     - `MONGODB_URI` = `<MONGODB_URI>` (obtida na Etapa A)
     - `SENTIA_DISPOSITIVO` = `cpu`
     - `SENTIA_SESSAO_MINUTOS` = `60`
     - `SENTIA_LIMITE_CSV_MB` = `10`
     - `SENTIA_LIMITE_COLETA` = `1000`
     - `SENTIA_LIMITE_BUSCAS_X_DIA` = `15`
     - `SENTIA_ADMIN_USUARIO` = `<USUARIO_ADMIN>`
     - `SENTIA_ADMIN_SENHA_HASH` = `<HASH_SCRYPT>`
     - `XFETCH_API_KEY` = `<XFETCH_API_KEY>` *(opcional; deixe vazio se não utilizar coleta paga no XFetch)*
6. **Publicar domínio HTTPS na porta `7860`:**
   - Acesse **Settings → Networking → Public Networking → Generate Domain**.
   - Informe a porta **`7860`** (correspondente ao `--port 7860` do Uvicorn).
   - Anote a URL gerada (formato `https://<SERVICO>.up.railway.app`) — ela será usada na Etapa C.

---

### Etapa C — Publicação e Configuração do Frontend no Streamlit Community Cloud

#### 1. Publicar o aplicativo em `share.streamlit.io`

1. Acesse [share.streamlit.io](https://share.streamlit.io/) e faça login com a conta GitHub com acesso ao repositório.
2. Clique em **Create app → Yup, I have an app** (ou **Deploy a public app from GitHub**).
3. Preencha os parâmetros de implantação:
   - **Repository:** repositório do projeto (`FGA0138-MDS-Ajax/2026.2-T03-Liskov` ou cópia de publicação sincronizada);
   - **Branch:** `developer`;
   - **Main file path:** `src/apresentacao/app.py`;
   - **App URL (custom subdomain):** defina uma URL amigável para o painel (ex.: `https://<SUBDOMINIO-SENTIA>.streamlit.app`).
4. Clique em **Advanced settings** (ou acesse **Settings → Secrets** logo após a criação) para configurar o modo de operação via TOML.

#### 2. Estratégia de Dois Modos de Operação (`mock` → `api`)

O painel lê sua configuração de variáveis de ambiente em [`src/apresentacao/config.py`](../../src/apresentacao/config.py). No Streamlit Community Cloud, todas as chaves de nível superior declaradas em **Settings → Secrets** (formato TOML) são injetadas automaticamente como variáveis de ambiente no processo Python.

##### Fase 1 — Validação inicial em modo `mock`

Antes mesmo de a API estar publicada ou conectada ao Atlas, recomenda-se subir o painel em modo `mock` para validar o build das dependências, o layout responsivo, os temas claro/escuro e a navegação:

```toml
SENTIA_FONTE_DADOS = "mock"
SENTIA_MOCK_CENARIO = "normal"
```

Nesse modo, o painel exibe o banner de demonstração com 17 análises fictícias, sem depender de rede externa ou banco de dados.

##### Fase 2 — Integração em produção em modo `api`

Com a API ativa e validada no Railway (Etapa B), abra o menu do aplicativo no Streamlit Community Cloud em **Manage app → Settings → Secrets** e substitua o conteúdo pelo bloco abaixo, apontando para a URL HTTPS gerada no Railway:

```toml
SENTIA_FONTE_DADOS = "api"
SENTIA_API_URL = "https://<URL-DA-API-NO-RAILWAY>.up.railway.app"
SENTIA_API_TIMEOUT_SEGUNDOS = 30
```

- **Por que `SENTIA_API_TIMEOUT_SEGUNDOS = 30`?** O valor padrão local (`5` segundos) é suficiente apenas para chamadas em `localhost` com modelo já aquecido. Em nuvem, o valor de **30 segundos** acomoda com segurança o tempo de inferência inicial do BERTweet em CPU (incluindo aquecimento do modelo na primeira requisição) e a latência de rede entre Streamlit Cloud, Railway e MongoDB Atlas, evitando falsos erros de timeout na interface.
- **Recarregamento automático:** ao clicar em **Save**, o Streamlit Community Cloud reinicia automaticamente o contêiner do aplicativo com as novas variáveis de ambiente. O banner de demonstração (`mock`) é desativado e o painel passa a consumir os endpoints reais da API:
  - Consultas públicas do dashboard: `GET /analises`, `GET /analises/resumo`, `GET /analises/termos`, `GET /analises/evolucao`;
  - Fluxo administrativo autenticado: `POST /auth/login`, `POST /auth/logout`, `POST /datasets`, `GET /coletas/fontes`, `POST /coletas`, `GET /coletas/{id_coleta}`.

---

## 3. Tabela Consolidada de Variáveis de Ambiente e Secrets

### Backend — Railway (aba *Variables*)

| Variável | Obrigatória | Valor de exemplo (placeholder) | Descrição |
|---|---|---|---|
| `MONGODB_URI` | Sim | `mongodb+srv://<USUARIO>:<SENHA>@<CLUSTER>.mongodb.net/sentia?retryWrites=true&w=majority` | URI de conexão TLS com o cluster MongoDB Atlas apontando para o banco `sentia`. |
| `SENTIA_DISPOSITIVO` | Sim | `cpu` | Dispositivo de inferência do BERTweet (`cpu` obrigatório no contêiner CPU-only). |
| `SENTIA_ADMIN_USUARIO` | Sim (para admin) | `<USUARIO_ADMIN>` | Nome de usuário para autenticação nas rotas administrativas (`/auth/login`). |
| `SENTIA_ADMIN_SENHA_HASH` | Sim (para admin) | `<HASH_SCRYPT>` | Hash `scrypt` gerado via `uv run python -m src.servico.autenticacao`. Nunca armazenar senha em texto puro. |
| `SENTIA_SESSAO_MINUTOS` | Opcional | `60` | Tempo de validade (em minutos) do token de sessão administrativa. |
| `SENTIA_LIMITE_CSV_MB` | Opcional | `10` | Tamanho máximo (em MB) permitido para upload de arquivos CSV em `POST /datasets`. |
| `SENTIA_LIMITE_COLETA` | Opcional | `1000` | Limite máximo de textos processados por coleta. |
| `SENTIA_LIMITE_BUSCAS_X_DIA` | Opcional | `15` | Limite diário global de buscas no X via pesquisa pública sem login. |
| `XFETCH_API_KEY` | Opcional | `<XFETCH_API_KEY>` | Chave de API do serviço externo XFetch para coleta real de publicações (pode envolver custo). |

### Frontend — Streamlit Community Cloud (*Settings → Secrets*, formato TOML)

| Chave TOML | Obrigatória | Valor de exemplo (placeholder) | Descrição |
|---|---|---|---|
| `SENTIA_FONTE_DADOS` | Sim | `"api"` (ou `"mock"` na validação inicial) | Define se o painel consome a API real (`"api"`) ou dados fictícios (`"mock"`). |
| `SENTIA_API_URL` | Sim (em modo `api`) | `"https://<URL-DA-API-NO-RAILWAY>.up.railway.app"` | Endereço HTTPS base da API publicada no Railway (sem barra final obrigatória). |
| `SENTIA_API_TIMEOUT_SEGUNDOS` | Recomendada | `30` | Tempo limite (em segundos) das requisições HTTP do painel para a API. |
| `SENTIA_MOCK_CENARIO` | Opcional (só `mock`) | `"normal"` | Cenário simulado (`"normal"`, `"vazio"` ou `"erro"`) usado apenas quando `SENTIA_FONTE_DADOS = "mock"`. |

---

## 4. Validação Pós-Deploy, Limitações Conhecidas e Boas Práticas Operacionais

### Roteiro de Verificação Ponta a Ponta

Execute a sequência abaixo após concluir as Etapas A, B e C:

1. **Saúde da API (`/health`):**
   - Acesse `https://<URL-DA-API-NO-RAILWAY>.up.railway.app/health` no navegador ou via `curl`:
     ```bash
     curl -i https://<URL-DA-API-NO-RAILWAY>.up.railway.app/health
     ```
   - **Resultado esperado:** `HTTP 200 OK` com corpo `{"status":"ok"}`.

2. **Documentação interativa e consulta ao banco (`/docs`):**
   - Abra `https://<URL-DA-API-NO-RAILWAY>.up.railway.app/docs` (Swagger UI).
   - Execute `GET /analises/resumo` sem filtros.
   - **Resultado esperado:** `HTTP 200 OK` com contadores JSON (zerados se o banco estiver recém-criado), confirmando que o Railway consegue autenticar e consultar o MongoDB Atlas.

3. **Acesso ao painel e login administrativo (Streamlit):**
   - Abra a URL do painel no Streamlit Community Cloud e confirme que o banner de dados fictícios (`mock`) **não** é exibido.
   - Acesse a página **Entrar** (`/administracao`) e faça login com as credenciais configuradas em `SENTIA_ADMIN_USUARIO` / `SENTIA_ADMIN_SENHA_HASH`.
   - **Resultado esperado:** sessão administrativa iniciada com acesso às abas de importação e gestão.

4. **Importação de CSV e classificação real com BERTweet:**
   - Envie um arquivo CSV válido pela área administrativa.
   - Acompanhe os logs do Railway para confirmar o carregamento do modelo `pysentimiento/bertweet-pt-sentiment` em CPU e a conclusão da classificação sem erro de memória (*OOM*).
   - Retorne ao **Dashboard** e verifique se os indicadores numéricos, distribuição por sentimento, termos frequentes e evolução temporal refletem os registros recém-importados.

5. **Conferência no Data Explorer do MongoDB Atlas:**
   - No painel do Atlas (**Database → Browse Collections**), abra o banco `sentia` e confira a presença e consistência dos documentos nas coleções `analises`, `registros`, `datasets` e `pesquisas`.

### Limitações Conhecidas e Boas Práticas Operacionais

- **Limite de vazão do MongoDB Atlas `M0` (~100 operações/segundo):** o tier gratuito `M0` impõe teto de operações por segundo e conexões simultâneas. Ao carregar datasets volumosos pela área administrativa, **divida os arquivos CSV em lotes menores (ex.: ~150 registros por arquivo)** em vez de enviar milhares de linhas em uma única requisição. Isso evita estrangulamento de escrita (*throttling*) no Atlas e reduz o risco de timeout HTTP durante a inferência em CPU.
- **Cold start da primeira inferência:** após um novo deploy ou reinício do contêiner no Railway, a primeira chamada de classificação precisa baixar/carregar os pesos do BERTweet para `/tmp/huggingface` e instanciar o modelo na RAM. As requisições seguintes reutilizam o analisador em cache (`lru_cache`) com tempo de resposta significativamente menor.
- **Consumo de memória e controle de custo:** monitore o gráfico de RAM na aba **Metrics** do Railway (esperado entre 1,2 GB e 1,8 GB após o carregamento do modelo) e mantenha o *Hard Usage Limit* ativo em US$ 5.
- **Gestão de segredos:** rotacione imediatamente `MONGODB_URI`, `SENTIA_ADMIN_SENHA_HASH` ou `XFETCH_API_KEY` caso haja suspeita de exposição, atualizando apenas a aba **Variables** do Railway (sem alterar arquivos do repositório).
