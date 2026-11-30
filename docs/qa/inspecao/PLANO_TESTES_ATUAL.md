# Plano de testes atual para inspeção

Data original de inspeção: **14/11/2026** (Base B: `developer`, `1723a7d62d55fa98fbf6eaf5cc9da80650dbe920`).
**Atualização de fechamento (T-05, T-06 e T-07 — Issue #112):** **30/11/2026** (`developer`, pós-PR #138).
Os resultados consolidados constam no [relatório de execução](RELATORIO_EXECUCAO.md).
Este documento não substitui o aceite formal da Product Owner.

## 5W1H e sincronização com o planejamento

| Pergunta | Definição operacional |
|---|---|
| What / o quê | Verificar contratos, aquisição/importação, classificação/pipeline (BERTweet + baseline), persistência MongoDB, API FastAPI (incluindo desempenho `< 2 s`), autenticação/administração e interface Streamlit; manter T01–T18 com RF/US, nível, limitações e execução na [matriz](MATRIZ_RASTREABILIDADE.md). |
| Why / por quê | Detectar defeitos antes da integração; demonstrar critérios aplicáveis sem apresentar mock como serviço externo nem cobertura de código como qualidade do modelo. Atende aos itens de definição, execução e correção da seção de testes (Issue `#112`, DEF-040 a DEF-043). |
| Who / quem | **Execução:** autores mantêm testes `unit` do próprio código; QA Renato (`Figueirin`) executa/mantém `#4`, `#10`, `#22`, `#32`, `#63` e T-05; ML Ricardo/Gabriel executa T08a/T08b (`#85`, `#103`); Banco Julia/Maria Eduarda executa `#20` e T-08; Frontend Juliana/Héllen executa `#27`–`#31` e T18. **Revisão técnica:** revisão cruzada por par diferente do autor via PR obrigatório (com apoio de QA Renato na conferência de evidências). **Aceite de escopo/produto:** exclusivamente Product Owner (Héllen). **Lacuna nos testes de API (T-06):** não há um único responsável formalmente definido nos documentos originais (rotas `#21` têm 4 assignees; QA `#22` ficou com Renato e `#26` com Héllen). *Proposta para aprovação da equipe:* atribuir a **execução contínua** aos autores de cada rota, a **revisão QA da suíte de API** a Renato (`Figueirin`) e o **aceite funcional** à PO (Héllen). |
| When / quando | **Contínuo:** a cada PR e push em `developer`/`main` via CI (`pytest` + `ruff` + `uv lock --check`). **Por entrega/Sprint:** cenários integrados com MongoDB real antes da Review e após correções na área afetada. **Por marco:** inferência/avaliação ML real (T08a/T08b) a cada candidato de modelo; inspeção visual T18 a cada mudança de layout/tema; teste de desempenho T-08 e usabilidade M3.1 (`#63`) antes da entrega final (Sprint 7). |
| Where / onde | **Local:** Linux/Windows com Python 3.11 (`.python-version`) e `uv.lock`. **CI:** GitHub Actions (`ubuntu-latest`) com serviço `mongo:7` descartável (`MONGODB_URI_TESTE=mongodb://127.0.0.1:27017`). **ML real:** ambiente local com grupo `--group ml` e pesos fixados (`726612815d49447cbfe3f55bbfc2993c1f5fad10`). **Usabilidade/Deploy:** ambiente web publicado (`#62`: Streamlit Community Cloud + Railway + MongoDB Atlas). **Regra:** suítes automatizadas nunca apontam para banco de produção. |
| How / como | `pytest` (com marcadores `unit`, `integration` e `component`), `pytest-cov`, `ruff`, FastAPI `TestClient`, `streamlit.testing.v1.AppTest`, mocks/fixtures controlados, MongoDB isolado, `scripts/medir_desempenho_consultas.py` (T-08) e sessões observadas com usuários externos (M3.1). Registrar SHA, comando, ambiente, contagens `PASS/FAIL/ERROR/SKIP` e evidência antes de integrar. |

### Estimativa de esforço (T-06 — estimativa retrospectiva de planejamento, elaborada em 30/11/2026)

Esta estimativa de **19–26 horas** por ciclo completo foi elaborada em **30/11/2026** (último dia do projeto, durante o fechamento documental) como **estimativa retrospectiva de planejamento**, servindo exclusivamente como **referência para os próximos ciclos** de execução e manutenção do plano de testes. Ela **não** representa o planejamento efetivamente utilizado nas Sprints 1 a 7, nem horas efetivamente trabalhadas, cronometradas ou aprovadas previamente:

| Atividade do Plano de Testes | Responsável principal | Esforço estimado | Periodicidade |
|---|---|---:|---|
| Escrita e manutenção de testes `unit` e `integration` (incluindo API) | Autores + QA (Renato) | 6–8 h | Por Sprint |
| Execução e manutenção de testes `component` (`streamlit.testing`) | Frontend + QA | 3–4 h | Por Sprint |
| Validação integrada com MongoDB real (`T09`–`T17`) e medição de desempenho (`T-08`) | QA + Banco | 3–4 h | Por marco / pré-release |
| Avaliação empírica ML real (`T08a`/`T08b`) e análise de erros | ML (Ricardo/Gabriel) | 4–6 h | Por candidato de modelo |
| Inspeção visual responsiva (`T18` — 8 larguras × 2 temas) e usabilidade (`M3.1`) | Frontend + QA + PO | 3–4 h | Pré-release / Sprint 7 |
| **Total estimado (ciclo completo com marco de entrega)** | **Equipe / QA** | **19–26 h** | **Sprint de entrega** |

## Classificação formal por níveis com marcadores Pytest (T-05 / DEF-040)

Os marcadores oficiais registrados em [`pytest.ini`](../../../pytest.ini) e documentados em [`tests/README.md`](../../../tests/README.md) são:

- **`@pytest.mark.unit`:** testes isolados de funções, métodos, validações, regras de negócio e clientes/adaptadores sob dublês/mocks.
- **`@pytest.mark.integration`:** testes de interação entre módulos, rotas da API FastAPI (`TestClient`), repositórios e persistência real em MongoDB.
- **`@pytest.mark.component`:** testes de componentes da aplicação, incluindo **todos os testes de interface Streamlit via `streamlit.testing.v1.AppTest`** e especificações de gráficos. **Orientação oficial (DEF-040):** testes com `streamlit.testing` são classificados como **`component`**, e **não** como E2E (testes E2E exigem navegador real contra serviços separados).
- **Múltiplos marcadores:** permitidos quando tecnicamente justificáveis (ex.: testes que combinam `AppTest` com API FastAPI real e MongoDB real recebem `@pytest.mark.component` e `@pytest.mark.integration`).

Comandos de execução por nível:

```bash
uv run pytest                  # suíte completa
uv run pytest -m unit          # somente unidade
uv run pytest -m integration   # somente integração
uv run pytest -m component     # somente componentes
uv run pytest -m "not unit and not integration and not component" --collect-only  # garante 0 sem classificação
```

## Níveis, tipos, técnicas e limites

| Grupo | Nível / tipo | Técnica e ferramentas | Oráculo e limite |
|---|---|---|---|
| Aquisição/CSV/adaptadores | Unidade e integração local de módulos; funcional/robustez | Partições de equivalência, limites, tabelas de decisão para rótulos, pytest parametrizado e tmp_path | Fixtures UTF-8 válidas/vazias/corrompidas, campos e descartes conhecidos; não comprova upload por UI nem corpus completo. |
| Classificador/pipeline | Unidade/contrato e integração de módulos; funcional/regressão | Analisador espião, injeção de falhas, testes de propriedades específicas (ordem/lote/preservação), BSON.encode | Texto, probabilidades, identidade, datas e saída esperados; o analisador falso não mede acurácia nem tokenizador real. |
| Experimentos/baseline | Unidade e integração offline; reprodutibilidade | Corpus sintético, seed, diferentes blocos, CLI, deduplicação, teste negativo de vazamento | Cotas exatas e partições disjuntas; treina baseline real pequeno, sem avaliação de generalização no BPSAD completo. |
| MongoDB | Unidade de validação + integração real de persistência | Fixtures de coleção/banco descartáveis, inserção/leitura, duplicação, filtros e erros | Documentos conhecidos e índices consultáveis; BSON.encode sozinho não substitui CRUD/validator do servidor. |
| API | Integração em processo/contrato; funcional, tratamento de erros e autenticação | TestClient contra app real, dependências substituídas, limites e combinações de filtros | Códigos HTTP, OpenAPI e JSON; coleção/pipeline simulados não comprovam servidor HTTP separado nem caminho completo com ML/MongoDB. |
| Administração/UI | Componente e integração em processo; funcional/negativo | AppTest, cliente real conectado ao TestClient em alguns cenários, HTTP falso nos demais | Login, sessão, upload/coleta, estados e indicadores; servidor/pipeline/banco têm substitutos. Não é teste em navegador nem auditoria completa de segurança. |
| ML real | Avaliação empírica em dataset identificado e smoke de inferência | Scripts versionados, partição congelada, matriz e medidas por classe, reprodução independente | Rótulo humano como referência; calcular acurácia/F1 separadamente. Sem dados/modelo reais, marcar NÃO EXECUTADO. |
| Ponta a ponta / usabilidade | Sistema e aceitação; funcional/visual/responsividade | Navegador, API em processo separado, banco isolado, pesos reais e cenários conhecidos | PO compara resultados e usabilidade; exigir evidências e registro de dados/ambiente. Não inferir de AppTest. |

A cobertura de linhas limita-se a `src`. Scripts de experimento têm testes, mas
não estão incluídos no denominador `--cov=src`. Nenhum limiar de cobertura novo é
criado neste documento. Falhas, erros e skips são classificados individualmente.

## Reconciliação de T04–T08 com o modelo adotado

A [issue #10](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/10)
e a [#86](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/86)
registram que T04–T07 e RF03–RF06 devem acompanhar o replanejamento de 29/10.
A proposta abaixo não altera retroativamente os PDFs históricos:

- **T04 / RF03:** validar que o texto original chega intacto ao adaptador,
  inclusive URLs, menções, emojis, acentos e pontuação. A limpeza mínima do
  baseline é testada separadamente, sem impor a transformação ao BERTweet.
- **T05 / RF04:** preservar stopwords/negações no caminho BERTweet; há teste
  explícito de negações. A decisão da [ADR-001](../../decisoes/ADR-001-nao-remover-stopwords-no-bertweet.md)
  precisa de conciliação/ratificação acadêmica; não declarar aprovação inexistente.
- **T06 / RF05:** verificar ausência de stemming externo no BERTweet. Os testes
  de preservação com espião cobrem o encaminhamento do texto; não executam o
  tokenizador do checkpoint real.
- **T07 / RF06:** a representação do BERTweet é interna ao modelo. TF-IDF é
  usado no baseline com treino e teste separados; não é etapa obrigatória antes
  do BERTweet. Testes de configuração/lote simulam `create_analyzer`.
- **T08 dividido em T08a (RF07 / US07) e T08b (RNF01 / US08):** a Visão v1.0.0,
  p. 37, registrava T08 com pré-condição histórica de modelo `.pkl` e texto
  vetorial. Conforme solicitação docente e a [issue #112](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/112)
  (tarefa T-03), o caso foi dividido:
  - **T08a:** valida a inferência funcional do `ClassificadorBertweet` com os
    pesos reais fixados (`pysentimiento/bertweet-pt-sentiment`, revisão
    `726612815d49447cbfe3f55bbfc2993c1f5fad10`), conferindo rótulos padronizados
    e probabilidades válidas.
  - **T08b:** mede o desempenho empírico do modelo (acurácia, precisão,
    revocação e F1 por classe) no conjunto de teste PC1 do BPSAD definido pela
    decisão **D-03** (2.000 textos, `seed 42`), comparando com a meta RNF01
    (`≥ 80%`).

T01–T18 têm uma linha própria na matriz, confrontada com a Visão v1.0.0,
seção 6.2, pp. 35–39: **T01 coleta**, **T02 importação**, T08 classificação
e T18 responsividade. T18 usa C06/RNF02 no roteiro, mas C06/RF02 no backlog
(p. 27); confirmar a divergência com PO. T11–T13 históricos requerem observação
pela UI; contratos de API isolados são cobertura parcial, não aceite integral.
A estratégia histórica (pp. 33–34) chama streamlit.testing de end-to-end e
prevê PR para main; este plano distingue AppTest de navegador/serviços reais e
registra o workflow observado em B: qualquer pull_request e pushes main/developer.

## Ambiente e reprodução

Na raiz, com Python da `.python-version` e uv instalado:

```bash
uv sync --locked
uv lock --check
make lint
uv run pytest -ra --cov=src --cov-report=term-missing
```

O [relatório](RELATORIO_EXECUCAO.md) registra os prefixos UV usados para isolar
cache e ambiente em `/tmp`, sem modificar dependências. Não foi criado `.env`.
As suítes reais de banco têm comportamento distinto:

- `tests/test_repositorio.py` usa `mongodb://localhost:27017`, banco fixo
  `sentia_teste_repositorio`, apagado antes/depois. `SENTIA_TESTES_SEM_MONGODB=1`
  pula esses testes; sem banco também pula, inclusive se CI estiver definido.
- `tests/test_persistencia_leitura.py` lê `MONGODB_URI_TESTE`, cria banco aleatório
  `sentia_teste_<id>` e o apaga ao final. Sem banco pula localmente, mas **falha
  se CI estiver definido**. A variável acima não desativa esta segunda suíte.
- O workflow configura `mongo:7` e `MONGODB_URI_TESTE` local. Para reprodução
  integrada, reservar instância descartável exclusivamente para testes; a fixture
  de repositório não consome a URI configurável da outra suíte.

ML real requer `uv sync --locked --group ml --group experimentos` e dados locais
com proveniência; consultar [experimentos](../../experimentos_bpsad.md). A opção
`--bertweet` habilita os pesos reais; sem ela o script avalia somente baseline.
A instalação padrão e CI não instalam o grupo ml. XFetch real não foi acionado;
os testes substituem HTTP e não usam créditos.

## Entrada, saída e tratamento de defeitos

**Entrada:** SHA/base identificados, dependências travadas, fixtures/dados conhecidos,
oráculos definidos, ambiente sem dados de produção, MongoDB disponível para os
casos reais. Mudanças de escopo T04–T08 e metas são propostas até ratificação.
Para avaliação científica, exigir hash/amostragem/revisões e autorização dos dados.

**Saída técnica por grupo:** nenhum FAIL/ERROR não resolvido; PASS/FAIL/ERROR/SKIP
publicados com ambiente e limitações; skips não contam como aprovação. Ausência
de serviço pode permitir concluir o grupo offline, mantendo integração pendente.
Saída de aceitação exige cenário real e aceite explícito da PO; não é consequência
automática de CI verde. T15–T17 não implementados não recebem PASS.

**Procedimento obrigatório para PRs corretivos (T-07 / DEF-043):** todo Pull Request de correção de defeito (`fix(...)`) deve registrar na descrição (seção *Evidência de Falha* do [`.github/PULL_REQUEST_TEMPLATE.md`](../../../.github/PULL_REQUEST_TEMPLATE.md)) os 9 itens abaixo, quando aplicáveis:

1. **Identificação da issue ou defeito** (ID do defeito ou número da issue).
2. **Descrição do comportamento esperado**.
3. **Descrição do comportamento observado**.
4. **Log original da falha** (saída real obtida antes da correção).
5. **Passos para reprodução** (cenário, comando ou entrada).
6. **Teste que valida a correção** (caminho e nome do teste automatizado ou roteiro manual).
7. **Resultado da execução após a correção** (saída/status `PASS` e regressão relevante executada).
8. **SHA do commit testado** (antes e/ou depois da correção).
9. **Referência ao PR corretivo** (número/link do PR vinculado).

*Regra de integridade histórica:* nunca fabricar logs retroativos nem simular evidências antigas para defeitos corrigidos antes da adoção desta regra; quando a saída original da falha não foi preservada (defeitos históricos anteriores a 30/11/2026), registrar explicitamente a ausência da evidência em [defeitos](DEFEITOS_E_CORRECOES.md).

**Critérios de suspensão/retomada:** ambiente incompatível, falha de coleta,
dados sem identificação ou serviço real indisponível suspendem somente os grupos
dependentes. Retomar após corrigir a causa e registrar novo comando/resultado,
preservando a tentativa anterior. Nenhuma evidência histórica substitui tentativa
local não executada.

## Pendências para o planejamento

Obter Mini-tarefa GQM separada e pacote de pré-inspeção; confirmar conflito RF02/RNF02 em T18; ratificar
roteiros T04–T07, meta RNF01 e responsáveis; revisar PRs #83/#89 ainda abertos;
reproduzir #85; demonstrar fluxo com MongoDB e pesos reais; concluir/revisar
T14–T17 conforme Sprint 6; executar inspeção visual/responsividade da #31.
Não alterar prioridade, Sprint ou requisito por inferência desta inspeção.
