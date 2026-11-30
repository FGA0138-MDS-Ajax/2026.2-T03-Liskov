---
title: Início
hide:
  - navigation
  - toc
---

<div class="sentia-hero" markdown>
<div markdown>
<div class="sentia-kicker">Grupo Liskov · Turma 03 · MDS UnB/FGA · 2026.2</div>

# SentIA

<div class="sentia-faixa"><span></span><span></span><span></span></div>

Análise de sentimentos em português. O SentIA reúne textos de redes sociais, classifica cada um como **positivo**, **neutro** ou **negativo** com o modelo BERTweet e mostra o resultado em um painel com indicadores, filtros e evolução no período.

[:material-rocket-launch-outline: Primeiros passos](primeiros-passos.md){ .md-button .md-button--primary }
[:material-file-document-outline: Documentos](documentos.md){ .md-button }
[:fontawesome-brands-github: Repositório](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov){ .md-button }
</div>

<div markdown>
![Painel do SentIA no tema claro](assets/painel/dashboard-claro.webp#only-light)
![Painel do SentIA no tema escuro](assets/painel/dashboard-escuro.webp#only-dark)
<div class="sentia-legenda">Painel do SentIA, 27/11/2026</div>
</div>
</div>

## Acesse rapidamente

<div class="grid cards" markdown>

-   :material-rocket-launch-outline:{ .lg .middle } **Primeiros passos**

    ---

    Pré-requisitos e o passo a passo para rodar o painel, a API e o banco na sua máquina.

    [:octicons-arrow-right-24: Começar](primeiros-passos.md)

-   :material-file-document-multiple-outline:{ .lg .middle } **Documentos do projeto**

    ---

    Documento de Visão, Documento de Arquitetura e plano de medição GQM, nas versões finais.

    [:octicons-arrow-right-24: Abrir documentos](documentos.md)

-   :material-notebook-edit-outline:{ .lg .middle } **Atas de reunião**

    ---

    Participantes, decisões e encaminhamentos de cada reunião da equipe.

    [:octicons-arrow-right-24: Ver atas](atas-reuniao/index.md)

-   :material-chart-box-outline:{ .lg .middle } **Métricas**

    ---

    Entrega por Sprint, burndown, defeitos, cobertura de testes e usabilidade (GQM).

    [:octicons-arrow-right-24: Ver métricas](metricas/index.md)

-   :material-account-group-outline:{ .lg .middle } **Equipe**

    ---

    Os oito integrantes do grupo Liskov e a responsabilidade de cada um.

    [:octicons-arrow-right-24: Conhecer a equipe](equipe/index.md)

-   :material-code-braces:{ .lg .middle } **Documentação técnica**

    ---

    Arquitetura implementada, contratos de dados e da API, inspeção, QA e decisões técnicas.

    [:octicons-arrow-right-24: Abrir documentação técnica](documentacao-tecnica.md)

</div>

## O que é o SentIA

<div class="grid" markdown>

!!! question "Problema"
    O volume de publicações em redes sociais é grande, e os textos são informais, com gírias, abreviações e emojis. Ler e classificar cada manifestação à mão é inviável, e a leitura por amostragem é subjetiva.

!!! tip "Solução"
    Um pipeline aberto e documentado de coleta, tratamento, classificação por aprendizado de máquina (BERTweet via PySentimiento) e visualização, voltado a textos em português.

!!! success "Para quem"
    Analistas, pesquisadores e equipes de comunicação ou marketing que precisam saber se a opinião sobre um tema, pessoa ou produto é positiva, negativa ou neutra, e como ela muda ao longo do tempo.

</div>

## Arquitetura

```mermaid
flowchart LR
    U([Usuário]) --> A["Apresentação<br/>Streamlit"]
    A -- HTTP/JSON --> S["Serviço<br/>FastAPI"]
    S --> P["Processamento<br/>Aquisição · Pipeline · BERTweet"]
    P --> D[("Dados<br/>MongoDB")]
    X["CSV · TweetSentBR · BPSAD<br/>X via XFetch"] --> P
```

| Camada | Responsabilidade | Código |
|---|---|---|
| Apresentação | Dashboard, filtros, pesquisa por assunto e área do Administrador | `src/apresentacao/` |
| Serviço | API REST, validação, autenticação e coordenação dos fluxos | `src/servico/` |
| Processamento | Aquisição, pipeline e classificação de sentimentos | `src/processamento/` |
| Dados | Conexão, índices, consultas e persistência | `src/dados/` |

## Tecnologias

| Área | Ferramentas |
|---|---|
| Linguagem e ambiente | Python 3.11 e `uv` |
| Painel | Streamlit |
| API | FastAPI e Uvicorn |
| Banco de dados | MongoDB e PyMongo |
| Processamento | pandas, NLTK e scikit-learn |
| Classificação | PySentimiento e PyTorch (BERTweet) |
| Qualidade | Pytest, pytest-cov, Ruff e GitHub Actions |
| Documentação | MkDocs Material |
