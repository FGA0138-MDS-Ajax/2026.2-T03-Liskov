# Relatório de execução e consulta de evidências

Inspeção: **14/11/2026**. Branch de entrega: **`inspecao/sol-medium`**, destino
`developer`. Base de código B: **`1723a7d62d55fa98fbf6eaf5cc9da80650dbe920`**,
confirmada por `git fetch origin` antes das edições. As mudanças de entrega são
documentais em `docs/metricas/` e `docs/qa/inspecao/`; nenhum código/teste/workflow
foi alterado. Não há merge, deploy ou homologação nesta entrega.

## Resultado principal

| Evidência | Ambiente | Resultado observado | Alcance |
|---|---|---|---|
| Local E2, 14/11/2026 19:00:37−03:00 (início no JUnit) | Linux Fedora, kernel 7.3.3-300.fc45.x86_64, x86_64; Python 3.11.17; uv 0.13.5; pytest 9.2.0; pytest-cov 7.1.0; coverage 7.17.2; Ruff 0.17.4; dependências de uv.lock | **814 coletados; 789 PASS, 0 FAIL, 0 ERROR, 25 SKIP, 10 warnings; 39,10 s; cobertura src 92%** (2699 statements, 212 missing) | Banco real indisponível localmente; mocks de ML/HTTP externo; sem pesos BERTweet nem XFetch real. Código de saída 0 da suíte não transforma SKIP em aprovação. |
| CI E1, execução em 13/11/2026, consultada em 14/11 | SHA B, ubuntu-latest, CPython 3.11.18, uv.lock, serviço mongo:7 | **814 PASS, 0 FAIL, 0 ERROR, 0 SKIP, 10 warnings; 21,40 s; cobertura src 93%** (2699 statements, 176 missing) | Integração real com banco nos testes que usam fixture de coleção; ML e XFetch simulados. Evidência remota consultada, não execução local. |
| Primeira tentativa local restrita | Mesmo código e ambiente de dependências; sandbox | 814 coletados, cinco casos iniciais concluídos; interrupção por timeout de 120 s, saída **124**, parada observada em `test_api.py`; **sem resultado final nem JUnit** | Causa exata não diagnosticada; repetição fora da restrição concluiu. Não classificar tentativa como falha funcional, PASS ou suíte completa. |

Fontes: [log local](evidencias/pytest-local.txt), [resumo estruturado derivado do
JUnit](evidencias/resumo-local.json), [tentativa restrita](evidencias/pytest-tentativa-restrita.txt),
[extrato do log do CI](evidencias/ci-base-extrato.txt),
[run remoto](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/actions/runs/43503741871)
e [job test](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/actions/runs/43503741871/job/132155891920).
Os logs locais substituem o caminho absoluto da worktree por `<REPO>` e
removem espaços finais de linhas da tentativa interrompida.
O JSON omite hostname e contém o hash SHA-256 do JUnit original temporário.
Contagens por arquivo abaixo foram derivadas do JUnit, sem substituir dados de
execução por quantidades históricas.

## Comandos efetivamente executados

O `.python-version` pede 3.11, ausente inicialmente no ambiente de execução.
O Python foi instalado e o ambiente virtual/cache mantidos fora do código:

```bash
UV_CACHE_DIR=/tmp/sentia-sol-medium-cache \
UV_PYTHON_INSTALL_DIR=/tmp/sentia-sol-medium-python \
uv python install 3.11

export UV_CACHE_DIR=/tmp/sentia-sol-medium-cache
export UV_PYTHON_INSTALL_DIR=/tmp/sentia-sol-medium-python
export UV_PROJECT_ENVIRONMENT=/tmp/sentia-sol-medium-venv
uv sync --locked
uv lock --check
make lint

COVERAGE_FILE=/tmp/sentia-sol-medium.coverage timeout 120s \
  uv run pytest -ra --cov=src --cov-report=term-missing \
  --junitxml=/tmp/sentia-sol-medium-pytest.xml \
  > /tmp/sentia-sol-medium-pytest-completo.txt 2>&1
```

| Comando | Saída e resultado |
|---|---|
| `git fetch origin` | Concluído após autorização para gravar metadados Git fora da worktree; `HEAD` e `origin/developer` em B. |
| `uv python install 3.11` | Instalado CPython 3.11.17. |
| `uv sync --locked` | Primeira tentativa sem intérprete; tentativa seguinte falhou por DNS no sandbox; repetição autorizada concluiu: 139 pacotes resolvidos, **62 instalados**, sem grupos ml/experimentos. Não alterou uv.lock. |
| `uv lock --check` | Saída 0: `Resolved 139 packages`. |
| `make lint` | Saída 0; `uv run ruff check src/apresentacao tests/test_painel_*.py` e `uv run ruff check --isolated --select F,E9 .`: `All checks passed!` em ambos. |
| pytest, primeira tentativa restrita | Arquivo de saída `/tmp/sentia-sol-medium-pytest.txt`; saída 124 após 120 s, sem resumo final. |
| pytest, repetição autorizada fora do sandbox | Saída 0, resumo local da tabela acima. Nenhum teste removido ou alterado. |
| Conferência aritmética do PR #89 | Python padrão somou matrizes e calculou acurácia/F1; valores coincidentes com JSON. Não é reprodução de inferência nem verificação do hash do CSV. Fórmula e resultados no [registro](../../metricas/REGISTRO_E_ANALISE.md). |

O timeout apenas limita a execução; a repetição terminou antes desse limite.
Não foram definidos `CI`, `SENTIA_TESTES_SEM_MONGODB`, URI de produção, chave
XFetch ou credenciais locais para forçar aprovação. Não foi criado `.env`.
SHA-256 de uv.lock inspecionado:
`2381e8b78eee786bdfd2ca0d2f087d88b48ac467d08f66c56c9975b951a8517a`.

## Skips, avisos e dependências reais

Os **25 SKIP** locais são: **17** em `test_persistencia_leitura.py` e **8** em
`test_repositorio.py`. Motivos literais: MongoDB de teste indisponível e MongoDB
local indisponível. O JSON contém os 25 node IDs/motivos; o log contém as linhas.
O arquivo de leitura tem 25 itens, dos quais oito testes unitários passam sem
banco; sete era a seleção histórica reportada no PR #88, não a contagem atual
de todos os testes sem banco.

`test_persistencia_leitura.py` usa `MONGODB_URI_TESTE` (padrão localhost), banco
aleatório e exige falha se `CI` estiver definido e o banco não responder.
`test_repositorio.py` usa URI localhost e banco fixo de teste, apaga esse banco
antes/depois e pula quando indisponível, inclusive no CI. Não confundir os
comportamentos. O workflow de B fornece `mongo:7`, healthcheck e
`MONGODB_URI_TESTE=mongodb://127.0.0.1:27017`; no log E1 não há skips.

Os dez avisos locais são de depreciação Starlette/httpx: uso de httpx no TestClient
e argumento timeout nesse cliente. Não foram suprimidos; não são falhas funcionais.
A atualização dessas dependências não pertence ao escopo documental.

**BERTweet real: NÃO EXECUTADO** nesta inspeção. O grupo ml não foi instalado;
analisadores/pipelines são substituídos nas suítes. Há baseline sklearn treinado
em corpus sintético pequeno, que não mede qualidade no corpus real. A inferência
de três exemplos em `docs/qa/pr44-pr45/` é evidência histórica, sem reexecução
atual e sem comprovar generalização.

**XFetch real na inspeção original de 14/11: NÃO EXECUTADO.** Naquela inspeção, os testes utilizaram requisições e respostas simuladas, sem consumo de créditos ou chamada à API paga. Posteriormente, em 29/11/2026, foi realizada uma execução complementar com uma chamada real ao XFetch, cujo resultado e limitações estão documentados na seção "Execução complementar — T-04 / T01 com XFetch real".

## Inspeção das fontes e governança

Antes das edições foram consultados Git e GitHub (API do plugin GitHub e gh):

- #81 integrado em B; #83 aberto, head `7009500027fe1acfbe6dad997ef79730453c29b3`;
  #89 aberto, head `4a0e338c2a4f919b7095c3821339228b9a7c620b`; #85/#86 abertas.
- #45/#67/#77/#88 mesclados; #67 e #88 tiveram como destino branches de autores,
  não developer diretamente. Integração posterior é verificável no histórico
  de B. Detalhes no [registro de defeitos](DEFEITOS_E_CORRECOES.md).
- `gh project list --owner FGA0138-MDS-Ajax --format json`: falhou por ausência
  do escopo `read:project`. SP/velocidade/burndown ficam N/D, sem concluir
  inexistência de dados no board nem solicitar mudança automática de permissões.
- Tentativa de criar `docs/inspecao-sol-medium` a partir de origin/developer:
  Git recusou porque `refs/heads/docs` existe. Foi preservada a branch docs e
  usada a branch exclusiva da worktree `inspecao/sol-medium`, cujo HEAD inicial
  era exatamente B. Esse é o desvio de nome em relação à ordem de trabalho.

Material acadêmico consultado: formulário do professor, arquivo local
`Formulario Inspeção_professor.pdf`, SHA-256
`21ffd871e1ea8d2dc95f465ff481053afa2f1a78b03370537fb89225636438cc`.
Texto extraído por `pdftotext -layout`; conferidos Quadro 6 (plano/GQM/coleta/análise)
e seção 3.5 de testes (plano/teoria/5W1H/execução/correções). O formulário contém
também numeração/quadros repetidos; não se escolheu ou atribuiu nota de inspeção.
A Mini-tarefa GQM separada e `PACOTE_PRE_INSPECAO_LISKOV.zip` continuam não
localizados; sua localização foi solicitada ao usuário. O GQM da Visão e o
roteiro completo de testes foram recuperados antes da publicação, conforme a
identificação abaixo. Nenhum PDF ou arquivo de instrução foi republicado.

## Fonte histórica recuperada

Na conferência final dos arquivos ZIP locais, foi localizado o pacote
`Correções Doc_Visao.zip`, SHA-256
`c5949c0b6f9d5c51d7aec324e4e73e106e1114d1f6fe733a8309f0f21605eab6`.
Foram lidos somente os materiais Liskov relevantes, sem republicar o arquivo
contendo trabalhos de outras equipes:

- PDF original `T03_Liskov -Documento de Visao do Produto e Projeto Escopo.pdf`,
  dentro do ZIP Liskov interno; 41 páginas, v1.0.0 de 30/09/2026. SHA-256
  `9da7c31fa07a012bfa68e541dcbdc18453075256377737253a7a3b84506c7ccd`.
- PDF de mesmo nome, anotado pelo professor, no pacote externo. SHA-256
  `0233fc7f48d259e1a893c19fd9a67ee599b34f6c634348e6e29e5a8499bd24a6`.

Comandos: extração seletiva com `zipfile.ZipFile` para `/tmp`, sem gravar originais
na worktree; `pdftotext -layout` em ambos; `pdfinfo` e SHA-256 via hashlib.
A versão anotada produziu avisos de aparência/streams no pdftotext, mas a extração
do original concluiu sem esses erros. O confronto textual usou o original como
referência e os comentários legíveis da cópia anotada como observações de revisão;
validação visual integral das anotações NÃO EXECUTADA.

Seções confrontadas: 5.1 (pp. 28–32, GQM), 6.1 (pp. 33–34, estratégia), 6.2
(pp. 35–39, T01–T18) e backlog (pp. 25–27). A fonte confirma T01 coleta, T02
importação, T08 classificação e T18 responsividade; registra RNF02 no roteiro e
RF02 no backlog para responsividade. O plano mantém essa divergência para decisão
formal. A revisão GQM inclui as questões de cobertura e concordância sem medidas
correspondentes no histórico, apontadas pelo professor, e preserva limites
históricos de 80%, 20% e 85%/70% como referências a fundamentar, sem criar resultados.

## Arquivos entregues e pendências

- `docs/metricas/PLANO_GQM_VIGENTE.md` e `REGISTRO_E_ANALISE.md`.
- Neste diretório: `PLANO_TESTES_ATUAL.md`, `MATRIZ_RASTREABILIDADE.md`,
  `RELATORIO_EXECUCAO.md`, `DEFEITOS_E_CORRECOES.md` e evidências textuais/JSON.

Pendências: revisão/aceite da PO; Mini-tarefa GQM separada/pacote de pré-inspeção;
conciliação RF02/RNF02 em T18 e novas pré-condições BERTweet de T04–T08;
reprodução independente da #85/PR #89; revisão do #83; coleta prospectiva de
SP/snapshots; aceite dos roteiros T04–T07 e decisões de meta/custo; testes reais
do fluxo completo; funcionalidades T14–T17 ainda incompletas conforme matriz.
O PR desta entrega é uma proposta para developer e **não representa homologação**.
Os seis documentos tiveram links relativos validados por script Python; contagens
por arquivo foram confrontadas com o JUnit. `git diff --cached --check` é a
verificação de espaços/formatação antes de cada commit. Alterações documentais
posteriores ao pytest não alteram o código B testado; não foi repetida a suíte
sem mudança de código.

## Contagens locais por arquivo

Fonte: JUnit da execução E2, agrupado pelo módulo de teste (classes parametrizadas
do mesmo módulo somadas). Cobertura detalhada por módulo de produção no log local.

| Arquivo em tests/ | Coletados | PASS | SKIP | FAIL/ERROR |
|---|---:|---:|---:|---:|
| `test_analisar_em_lotes.py` | 5 | 5 | 0 | 0 |
| `test_api.py` | 17 | 17 | 0 | 0 |
| `test_api_administracao.py` | 50 | 50 | 0 | 0 |
| `test_aquisicao.py` | 25 | 25 | 0 | 0 |
| `test_auditoria_datasets.py` | 3 | 3 | 0 | 0 |
| `test_avaliacao.py` | 16 | 16 | 0 | 0 |
| `test_classificacao.py` | 14 | 14 | 0 | 0 |
| `test_comparar_modelos.py` | 5 | 5 | 0 | 0 |
| `test_consultas_api.py` | 48 | 48 | 0 | 0 |
| `test_csv_importer.py` | 96 | 96 | 0 | 0 |
| `test_database.py` | 35 | 35 | 0 | 0 |
| `test_experimentos_bpsad.py` | 14 | 14 | 0 | 0 |
| `test_importacao.py` | 20 | 20 | 0 | 0 |
| `test_integracao_conjunta.py` | 10 | 10 | 0 | 0 |
| `test_painel_administracao.py` | 75 | 75 | 0 | 0 |
| `test_painel_arquitetura.py` | 18 | 18 | 0 | 0 |
| `test_painel_config.py` | 12 | 12 | 0 | 0 |
| `test_painel_filtros.py` | 18 | 18 | 0 | 0 |
| `test_painel_fonte_api.py` | 92 | 92 | 0 | 0 |
| `test_painel_fonte_mock.py` | 7 | 7 | 0 | 0 |
| `test_painel_transformacoes.py` | 11 | 11 | 0 | 0 |
| `test_painel_ui.py` | 18 | 18 | 0 | 0 |
| `test_persistencia_leitura.py` | 25 | 8 | 17 | 0 |
| `test_pesquisa_hibrida.py` | 9 | 9 | 0 | 0 |
| `test_pipeline.py` | 19 | 19 | 0 | 0 |
| `test_qa_t09_t10.py` | 19 | 19 | 0 | 0 |
| `test_repositorio.py` | 72 | 64 | 8 | 0 |
| `test_xfetch.py` | 58 | 58 | 0 | 0 |
| `test_xfetch_pipeline.py` | 3 | 3 | 0 | 0 |
| **Total (29 arquivos)** | **814** | **789** | **25** | **0** |

## Execução complementar — T-04 / T01 com XFetch real

**Data:** 29/11/2026
**Responsável:** Breno
**Issue:** [#112 — Execução e registro dos testes para a documentação final](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/112)
**Tarefa:** T-04 — executar T01 usando o XFetch real.

Esta execução é posterior à inspeção original de 14/11/2026. Seus resultados
são apresentados separadamente e não substituem nem alteram as evidências
históricas daquela inspeção.

### 1. Chamada real à API XFetch

Foi executada uma chamada à função `buscar_tweets_xfetch`, utilizando a API
real do XFetch, com solicitação de um único tweet, limite de uma página e uma
página máxima.

**Comando executado:**

```powershell
uv run python -c "from src.processamento.aquisicao.xfetch import buscar_tweets_xfetch; r = buscar_tweets_xfetch('termo de teste lang:pt', quantidade=1, limite_por_pagina=1, max_paginas=1); print({'quantidade': len(r), 'fonte': sorted({x['fonte'] for x in r}), 'campos': sorted(r[0].keys()) if r else []})"
```

**Resultado observado: chamada real concluída com retorno de um registro.**

- Quantidade solicitada: 1.
- Quantidade retornada: 1.
- Fonte identificada: `X`.
- Campos presentes: `data_publicacao`, `fonte`, `id_origem`, `metadados`, `rotulo_original`, `rotulo_padronizado` e `texto_original`.
- Chave de API: não exposta.

A execução comprova que a integração conseguiu realizar uma consulta à API
real e normalizar o registro retornado. O resultado não comprova, isoladamente,
a persistência no MongoDB nem a execução completa da classificação pelo BERTweet.
O registro da execução e os demais arquivos de evidência estão em
[`evidencias/t01-xfetch-real-2026-11-29/`](evidencias/t01-xfetch-real-2026-11-29/).

### 2. Testes automatizados do XFetch

**Comando:**

```powershell
uv run pytest tests/test_xfetch.py -v
```

**Resultado: 58 passed em 0,26 s.**

Foram aprovados os testes de normalização, validação de parâmetros, paginação,
remoção de duplicatas, tratamento de erros HTTP, timeout, validação do envelope
da resposta e proteção da chave de API.

### 3. Suíte completa de testes

**Comando:**

```powershell
uv run pytest -ra --cov=src --cov-report=term-missing
```

**Resultado observado:**

- Testes coletados: 837.
- PASS: 808.
- SKIP: 29.
- FAIL: 0.
- ERROR: 0.
- Warnings: 9.
- Tempo: 68,11 segundos.
- Cobertura total de `src`: 91% (3.176 statements, 271 missing).

Os 29 testes ignorados dependiam de uma instância MongoDB indisponível no
ambiente local: 20 em `test_persistencia_leitura.py` e 9 em `test_repositorio.py`.

Os nove avisos foram relacionados a depreciações de Starlette/httpx no uso do
`TestClient`; não representaram falhas nos testes.

A suíte incluiu, entre outros, os módulos `test_xfetch.py`,
`test_xfetch_pipeline.py`, `test_pesquisa_hibrida.py` e
`test_api_administracao.py`.

### 4. Verificações estáticas e dependências

| Comando | Resultado |
|---|---|
| `uv run ruff check src/apresentacao tests/test_painel_*.py` | PASS |
| `uv run ruff check --isolated --select F,E9 .` | PASS |
| `uv lock --check` | PASS — 139 pacotes resolvidos |

O primeiro comando de execução agrupada de testes não foi concluído porque o
arquivo `tests/test_pesquisa_usuario_api.py` não existia na worktree. O pytest
encerrou a coleta com zero testes. A suíte completa foi executada posteriormente
e terminou com saída 0.

### 5. Limitações e alcance da evidência

Esta execução acrescenta evidência de comunicação com a API real do XFetch e
de funcionamento dos testes automatizados da integração.

Não foram comprovados nesta execução:

- Persistência real dos tweets adquiridos no MongoDB.
- Deduplicação de registros entre consultas reais e persistidas.
- Fluxo completo de navegador, API, MongoDB e pesos reais do BERTweet.
- Comportamento dos limites diários e do cache em operação real com múltiplos usuários.

**Conclusão:** a aquisição real pelo adaptador XFetch foi executada com sucesso,
e os testes automatizados e a suíte completa passaram. A validação de ponta a
ponta permanece parcial devido à indisponibilidade do MongoDB local e à ausência
de execução conjunta com os pesos reais do modelo.

Esta execução complementar não representa homologação integral do sistema nem
conclusão automática das demais tarefas da Issue #112.

## Execução complementar — T-03 / T08a e T08b (BERTweet real e avaliação D-03)

**Data:** 29/11/2026
**Responsáveis:** Ricardo e Gabriel
**Issue:** [#112 — Execução e registro dos testes para a documentação final](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/112)
**Tarefa:** T-03 — dividir T08 em T08a e T08b e executar ambos.
**Base de código:** `developer`, commit `5813df516794dad2df80c8576b4ac421cb568849`.

Esta execução é posterior à inspeção original de 14/11/2026 e não substitui nem
altera os registros históricos daquela inspeção.

### Resumo de execução (Resultado, Reparos e Ciclos)

| Caso | Escopo | Resultado | Reparos | Ciclos | Evidência |
|---|---|---|---:|---:|---|
| **T08a** | Inferência real do `ClassificadorBertweet` com pesos fixados (`726612815d49447cbfe3f55bbfc2993c1f5fad10`) | **PASS** | 0 | 1 | [`t08a-inferencia-real.json`](evidencias/t08-bertweet-real-2026-11-29/t08a-inferencia-real.json), [`pytest-t08.log`](evidencias/t08-bertweet-real-2026-11-29/pytest-t08.log) |
| **T08b** | Desempenho do modelo no conjunto da D-03 (teste PC1 do BPSAD, 2.000 textos, meta RNF01 ≥ 80%) | **FAIL** (meta ≥ 80% não atingida; limitação ratificada na D-03) | 1 (tentativa #103 / PR #109) | 2 | [`t08b-avaliacao-d03.json`](evidencias/t08-bertweet-real-2026-11-29/t08b-avaliacao-d03.json) |

Documentação detalhada: [`evidencias/t08-bertweet-real-2026-11-29/README.md`](evidencias/t08-bertweet-real-2026-11-29/README.md).

### 1. T08a — Inferência com pesos reais (RF07 / US07)

Foi instanciado `ClassificadorBertweet()` em CPU (Windows 11, Python 3.12.10,
`torch 2.15.0+cpu`, `pysentimiento 0.7.3`, `transformers 5.22.2`), carregando o
checkpoint `pysentimiento/bertweet-pt-sentiment` na revisão fixada
`726612815d49447cbfe3f55bbfc2993c1f5fad10` em `2,68 s`.

- Lote de 6 textos (positivo, negativo, neutro, negação e tweet com menção/URL/emoji)
  inferido em `0,0423 s`, retornando rótulos padronizados (`positivo`, `negativo`,
  `neutro`) e probabilidades válidas em `[0, 1]` somando `1,0`.
- `prever(str)` e `prever_com_probabilidades([])` validados contra o contrato.
- Suíte automatizada de apoio (`test_classificacao.py`, `test_avaliacao.py`,
  `test_bertweet_dispositivo.py`, `test_experimentos_bpsad.py`): **88 passed,
  0 failed** em `8,70 s`.

**Conclusão T08a:** **PASS**.

### 2. T08b — Desempenho por classe no conjunto da D-03 (RNF01 / US08)

Executado via `scripts/experimentos/validar_bpsad.py --bertweet` sobre
`data/BPSAD/amostra_pc1.csv` (SHA-256 `607fd459fdf7cb1721d154dce7322d9256d9dcd9d4cc712ccc589907eeb659b6`,
partição de teste com `2.000` textos, `seed 42`, lote `32`).

- **BERTweet original (produção na API):** Acurácia `67,70%` | F1 macro `55,43%` | Tempo `76,39 s` | RSS `1,09 GB`.
  - `positivo` (1.371): Precisão `85,21%`, Revocação `75,20%`, F1 `79,89%`.
  - `negativo` (319): Precisão `52,42%`, Revocação `78,06%`, F1 `62,72%`.
  - `neutro` (310): Precisão `23,49%`, Revocação `23,87%`, F1 `23,68%`.
- **Baseline comparativo (TF-IDF + Regressão Logística):** Acurácia `70,10%` | F1 macro `59,65%` | Tempo `0,65 s`.

**Conclusão T08b:** **FAIL** frente à meta de acurácia ≥ 80% da RNF01. Conforme
decisão **D-03** (#86), após a tentativa de ajuste fino (#103 / PR #109) atingir
`77,80%` no PC1 mas regredir de `83,90%` para `64,87%` no TweetSentBR, o modelo
original foi mantido na API e novos refinamentos ficaram registrados como
trabalho futuro.

### 3. Limitações e alcance da evidência

Esta execução comprova a inferência funcional do checkpoint real fixado e
reproduz formalmente as métricas por classe no conjunto da D-03. Não comprova
independência do conjunto em relação ao pré-treinamento público do checkpoint
nem substitui testes integrados de navegador/API/MongoDB.

## Execução complementar — T-08 / meta de 2 s nas consultas

**Data:** 29/11/2026
**Responsáveis:** Julia e Maria Eduarda
**Issue:** [#112 — Execução e registro dos testes para a documentação final](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/112)
**Tarefa:** T-08 — medir se 95% das consultas respondem em até 2 s.
**Commit medido:** `375bdae` (`developer`).

### 1. Protocolo

| Item | Definição |
|---|---|
| Volume de dados | 10.000 análises sintéticas numa base separada (`sentia_desempenho`), geradas com semente 42. O volume fica acima da base real conferida em 28/11 (9.292 análises). 10% dos textos não têm data de publicação (D-04). |
| Carga | 10 usuários simultâneos. Cada um faz 10 visitas ao painel, e cada visita chama as 4 rotas usadas pelo painel (`/analises`, `/analises/resumo`, `/analises/termos` e `/analises/evolucao`) em 5 combinações de filtro (sem filtro, período, sentimento, assunto e tudo junto), em ordem aleatória. Total: 2.000 requisições. Uma visita de aquecimento não entra na conta. |
| Ferramenta | [`scripts/medir_desempenho_consultas.py`](../../../scripts/medir_desempenho_consultas.py): sobe a API real com o Uvicorn e mede cada requisição HTTP com `time.perf_counter`. |
| Critério | Pelo menos 95% das requisições com HTTP 200 em até 2 s. Uma resposta com erro conta como fora da meta. |
| Ambiente | Notebook Windows 11, Intel de 16 núcleos, Python 3.11.15, MongoDB 8.3.13 em Docker, API e banco na mesma máquina, 1 processo do Uvicorn. |

**Comando:**

```powershell
uv run python scripts/medir_desempenho_consultas.py --saida docs/qa/evidencias/t08-desempenho-2026-11-29
```

Antes da medição, conferimos que cada filtro devolve textos na base de 10.000 (de 265, no
filtro combinado, a 10.000, sem filtro), para que uma resposta vazia não pareça rápida.

### 2. Resultado: PASS

**99,75% das 2.000 requisições responderam em até 2 s**, com 0 erros. Mediana de 0,714 s,
p95 de 1,350 s e máximo de 2,118 s.

| Rota | Requisições | Erros | Mediana (s) | p95 (s) | Máximo (s) | Até 2 s |
|---|---:|---:|---:|---:|---:|---:|
| /analises | 500 | 0 | 0,635 | 1,178 | 1,815 | 100,00% |
| /analises/resumo | 500 | 0 | 0,601 | 1,200 | 1,449 | 100,00% |
| /analises/termos | 500 | 0 | 0,951 | 1,638 | 2,118 | 99,00% |
| /analises/evolucao | 500 | 0 | 0,652 | 1,191 | 1,695 | 100,00% |

| Filtro | Requisições | Erros | Mediana (s) | p95 (s) | Máximo (s) | Até 2 s |
|---|---:|---:|---:|---:|---:|---:|
| sem filtro | 400 | 0 | 0,742 | 1,596 | 2,084 | 99,50% |
| período | 400 | 0 | 0,675 | 1,231 | 1,612 | 100,00% |
| sentimento | 400 | 0 | 0,724 | 1,384 | 2,058 | 99,50% |
| assunto | 400 | 0 | 0,749 | 1,338 | 2,118 | 99,75% |
| combinado | 400 | 0 | 0,680 | 1,218 | 1,392 | 100,00% |

Evidência: [`evidencias/t08-desempenho-2026-11-29/`](../evidencias/t08-desempenho-2026-11-29/)
(`resultados.json` e `resumo.md`).

### 3. Observações e limitações

- A rota mais lenta é a de termos frequentes, que lê até 5.000 textos para contar as palavras.
- Com 1 usuário só, na mesma base de 10.000 e com 100 requisições, o p95 foi de 0,304 s e o
  máximo de 0,401 s. Com 10 simultâneos, a mediana sobe para cerca de 0,7 s. Uma causa provável,
  que não foi medida à parte, é que cada requisição abre uma conexão nova com o MongoDB e
  confere os índices (`obter_colecao_analises`). Reaproveitar a conexão é uma melhoria
  possível, mas não foi necessária para atingir a meta.
- A medição foi feita com API e banco na mesma máquina. Não mede a rede nem o ambiente
  publicado na web (#62), e os textos são sintéticos, não coletados.
- O teste mede só as consultas do Usuário. A importação e a coleta, que passam pelo BERTweet,
  não estão nesta meta.
