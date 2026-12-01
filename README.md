# SentIA — Análise de Sentimentos

O **SentIA** é uma plataforma web que mostra se a opinião do público sobre um assunto é **positiva, negativa ou neutra**, e como ela muda ao longo do tempo. Ele reúne textos em português, classifica o sentimento de cada um com um modelo de linguagem e apresenta o resultado num painel com gráficos, resumo e filtros.

**Projeto:** Grupo Liskov — Turma 03 · Métodos de Desenvolvimento de Software (MDS) · Universidade de Brasília (UnB/FGA) · 2026.2

<p align="center">
  <a href="https://sentiaunb.streamlit.app/"><b>🚀 Acessar o SentIA</b></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="https://fga0138-mds-ajax.github.io/2026.2-T03-Liskov/"><b>📚 Documentação e mais informações</b></a>
</p>

## Equipe

Grupo **Liskov**, Turma 03 de MDS (UnB/FGA, 2026.2).

<table>
  <tr>
    <td align="center" valign="top" width="25%">
      <a href="https://github.com/Cliciah"><img src="https://github.com/Cliciah.png?size=120" width="100" height="100" alt="Foto de Héllen Clícia Barros Rego"></a><br>
      <b>Héllen Clícia Barros Rego</b><br>
      <sub>Product Owner e Frontend</sub><br>
      <sub><a href="https://github.com/Cliciah">@Cliciah</a></sub>
    </td>
    <td align="center" valign="top" width="25%">
      <a href="https://github.com/Figueirin"><img src="https://github.com/Figueirin.png?size=120" width="100" height="100" alt="Foto de Renato Rodrigues Campos Filho"></a><br>
      <b>Renato Rodrigues Campos Filho</b><br>
      <sub>Scrum Master e testes</sub><br>
      <sub><a href="https://github.com/Figueirin">@Figueirin</a></sub>
    </td>
    <td align="center" valign="top" width="25%">
      <a href="https://github.com/Brenowr"><img src="https://github.com/Brenowr.png?size=120" width="100" height="100" alt="Foto de Breno Weber Rabelo"></a><br>
      <b>Breno Weber Rabelo</b><br>
      <sub>Dados e Machine Learning</sub><br>
      <sub><a href="https://github.com/Brenowr">@Brenowr</a></sub>
    </td>
    <td align="center" valign="top" width="25%">
      <a href="https://github.com/Gabriel-Ma7os"><img src="docs/assets/equipe/gabriel.jpg" width="100" height="100" alt="Foto de Gabriel Souza de Matos"></a><br>
      <b>Gabriel Souza de Matos</b><br>
      <sub>Machine Learning</sub><br>
      <sub><a href="https://github.com/Gabriel-Ma7os">@Gabriel-Ma7os</a></sub>
    </td>
  </tr>
  <tr>
    <td align="center" valign="top" width="25%">
      <a href="https://github.com/Ricardo-909-Leal"><img src="docs/assets/equipe/ricardo.jpg" width="100" height="100" alt="Foto de Ricardo Eduardo da Silva Leal"></a><br>
      <b>Ricardo Eduardo da Silva Leal</b><br>
      <sub>Machine Learning</sub><br>
      <sub><a href="https://github.com/Ricardo-909-Leal">@Ricardo-909-Leal</a></sub>
    </td>
    <td align="center" valign="top" width="25%">
      <a href="https://github.com/lianeiv"><img src="https://github.com/lianeiv.png?size=120" width="100" height="100" alt="Foto de Julia Neiva Lima"></a><br>
      <b>Julia Neiva Lima</b><br>
      <sub>Banco de dados</sub><br>
      <sub><a href="https://github.com/lianeiv">@lianeiv</a></sub>
    </td>
    <td align="center" valign="top" width="25%">
      <a href="https://github.com/MariaEduarda-jg"><img src="https://github.com/MariaEduarda-jg.png?size=120" width="100" height="100" alt="Foto de Maria Eduarda de Jezus Guimarães"></a><br>
      <b>Maria Eduarda de Jezus Guimarães</b><br>
      <sub>Banco de dados</sub><br>
      <sub><a href="https://github.com/MariaEduarda-jg">@MariaEduarda-jg</a></sub>
    </td>
    <td align="center" valign="top" width="25%">
      <a href="https://github.com/ajunipero"><img src="https://github.com/ajunipero.png?size=120" width="100" height="100" alt="Foto de Juliana Silva Teixeira"></a><br>
      <b>Juliana Silva Teixeira</b><br>
      <sub>Frontend</sub><br>
      <sub><a href="https://github.com/ajunipero">@ajunipero</a></sub>
    </td>
  </tr>
</table>


## Sobre o projeto

### O problema

As redes sociais concentram opiniões espontâneas sobre produtos, marcas, figuras públicas e acontecimentos. Para empresas, pesquisadores e equipes de comunicação, isso é um termômetro da percepção do público. Mas o volume é enorme, e os textos são curtos e informais, cheios de gírias, abreviações, emojis e ironia. Ler e classificar cada publicação à mão é inviável, e a leitura por amostragem é subjetiva.

Falta, portanto, uma forma **sistemática, rápida e reprodutível** de saber qual é a opinião predominante sobre um assunto e como ela varia no período.

### A solução

O SentIA automatiza as quatro etapas que faltam a quem faz essa análise à mão:

| Etapa | O que o SentIA faz |
|---|---|
| **Aquisição** | Reúne os textos numa base própria: o Administrador importa arquivos CSV e coleta publicações recentes do X pelo serviço XFetch; o Usuário pode completar um assunto com textos do X. |
| **Classificação** | Envia o texto original, sem cortes, ao **BERTweet para português** (`pysentimiento/bertweet-pt-sentiment`), um modelo pré-treinado em redes sociais que considera negações e contexto. Cada texto recebe a classe e a probabilidade de cada classe. |
| **Persistência** | Guarda os textos e os resultados no MongoDB, sem duplicatas, para que cada análise não recomece do zero. |
| **Apresentação** | Mostra a distribuição dos sentimentos, um resumo textual, os termos mais frequentes, a evolução no período e a lista de textos, com filtros por assunto, período e sentimento, nos temas claro e escuro. |

O assunto não é fixo: é o termo que a pessoa pesquisa.

### Para quem

- **Usuário** (sem login): analistas, pesquisadores e equipes de comunicação ou marketing. Escolhe o assunto, aplica os filtros e interpreta os gráficos e o resumo, sem precisar saber processamento de linguagem natural.
- **Administrador** (com login): opera a plataforma. Importa CSV, coleta textos por assunto e acompanha o processamento.

### O que o diferencia

Ferramentas comerciais de monitoramento, como Brandwatch, Sprinklr e Brand24, também medem sentimento. Mas são pagas, de propósito amplo e nem sempre explicam como o cálculo é feito. O SentIA é um projeto acadêmico, aberto e documentado de ponta a ponta, voltado a textos em português. O desempenho do modelo é medido e publicado, inclusive quando não atinge a meta.

> As classificações são previsões de um modelo. Ironia, sarcasmo e diferenças entre os textos de treino e os analisados afetam o resultado, e uma amostra não deve ser generalizada para toda a população.

## Tecnologias

| Responsabilidade | Tecnologias |
|---|---|
| Linguagem e ambiente | Python 3.11, `uv` |
| Interface | Streamlit |
| API | FastAPI, Uvicorn |
| Banco de dados | MongoDB (Atlas em produção), PyMongo |
| Classificação principal | PySentimiento, BERTweet e PyTorch (dependências opcionais do grupo `ml`) |
| Baseline e experimentos | scikit-learn, TF-IDF e Regressão Logística |
| Dados e utilitários | pandas, requests, python-dotenv e joblib; NLTK também consta nas dependências declaradas do projeto |
| Qualidade | pytest, pytest-cov e Ruff |
| Integração contínua | GitHub Actions; a CI provisiona MongoDB `mongo:7` para os testes de persistência |
| Publicação | Streamlit Community Cloud (painel), Railway (API) e MongoDB Atlas (banco) |
| Portal de documentação | MkDocs Material, publicado no GitHub Pages a partir da branch `docs` |

As versões são controladas por `pyproject.toml` e `uv.lock`. O PySentimiento e o PyTorch são instalados separadamente para permitir que a demonstração básica não precise baixar o modelo e suas dependências pesadas.

## Configuração

Para rodar uma instância própria, configure o ambiente como abaixo; o passo a passo completo de execução está em **[Primeiros passos](https://fga0138-mds-ajax.github.io/2026.2-T03-Liskov/primeiros-passos/)**.

### 1. Arquivo `.env`

Copie o modelo e edite a cópia local. O `.env` nunca deve ser versionado.

```bash
cp .env.example .env        # no PowerShell: Copy-Item .env.example .env
```

| Variável | Para que serve |
|---|---|
| `SENTIA_FONTE_DADOS` | `mock` (demonstração, sem banco) ou `api` (dados reais) |
| `SENTIA_API_URL` | Endereço da API que o painel consulta |
| `MONGODB_URI` | Conexão com o MongoDB, por exemplo `mongodb://localhost:27017/sentia` |
| `SENTIA_ADMIN_USUARIO` / `SENTIA_ADMIN_SENHA_HASH` | Login do Administrador (veja o passo 2). Sem eles, a administração fica bloqueada |
| `XFETCH_API_KEY` | Opcional. Chave do XFetch para coletar textos do X; cada consulta tem custo |
| `SENTIA_LIMITE_BUSCAS_X_DIA` | Máximo de buscas no X por dia na pesquisa do Usuário (padrão `15`) |
| `SENTIA_DISPOSITIVO` | `cpu` (padrão), `cuda`, `auto`, `xpu` ou `mps` para o BERTweet |

A lista completa, com os valores padrão, está no [`.env.example`](.env.example).

### 2. Senha do Administrador

A API não guarda a senha, só o hash dela (scrypt). Gere o hash com o comando abaixo; a senha é pedida no terminal e não aparece na tela:

```bash
uv run python -m src.servico.autenticacao
```

Copie o valor impresso para o `.env`:

```dotenv
SENTIA_ADMIN_USUARIO=seu_usuario
SENTIA_ADMIN_SENHA_HASH=<hash gerado>
SENTIA_SESSAO_MINUTOS=60
```

Com isso, o Administrador entra pelo painel para importar CSV e coletar textos. O mesmo login é exigido para gravar análises pela API (`POST /analises`).

## Documentação

Tudo sobre o projeto fica no **[portal](https://fga0138-mds-ajax.github.io/2026.2-T03-Liskov/)**:

| Página do portal | O que tem |
|---|---|
| [Documentos do projeto](https://fga0138-mds-ajax.github.io/2026.2-T03-Liskov/documentos/) | Documento de Visão v1.2.0, Documento de Arquitetura v1.2.0 e Mini-tarefa GQM v3.0 (PDF), com as versões anteriores |
| [Primeiros passos](https://fga0138-mds-ajax.github.io/2026.2-T03-Liskov/primeiros-passos/) | Instalação e execução local, API, MongoDB, GPU e testes |
| [Métricas](https://fga0138-mds-ajax.github.io/2026.2-T03-Liskov/metricas/) | Entrega por Sprint, burndown, defeitos, cobertura de testes e usabilidade (GQM) |
| [Documentação técnica](https://fga0138-mds-ajax.github.io/2026.2-T03-Liskov/documentacao-tecnica/) | Arquitetura, contratos de dados e da API, deploy, datasets, classificação e gestão |
| [Atas de reunião](https://fga0138-mds-ajax.github.io/2026.2-T03-Liskov/atas-reuniao/) | Registro das reuniões da equipe |

No repositório, o [índice da documentação](docs/README.md) organiza os arquivos de `docs/`, e o [CHANGELOG](CHANGELOG.md) registra as alterações por versão.

