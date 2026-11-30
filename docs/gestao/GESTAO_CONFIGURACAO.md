# Gestão de Configuração e Auditoria de Governança — SentIA

- **Projeto:** SentIA — Análise de Sentimentos em Português
- **Grupo:** Liskov — Turma 03 (MDS — UnB/FGA, 2026.2)
- **Corte histórico original:** `origin/developer` @ `1723a7d62d55fa98fbf6eaf5cc9da80650dbe920` (`13/11/2026`, auditado em **14/11/2026**).
- **Atualização de regularização (Issue `#110` — R-01, R-03, R-04, R-05 e R-06):** **30/11/2026** (`origin/developer` @ `70c6aeb`).
- **Referência no Formulário de Inspeção:** **Quadro 5 — Gestão de Configuração** (subseção `3.2` no corpo e item `3.3 - GC (10%)` nos pesos da Seção 5; critérios *i*: definição de ICs e políticas de branches/commits; *ii*: cumprimento efetivo pelo grupo).

---

## 1. Catálogo de Itens de Configuração (ICs) — R-05 (DEF-020)

A tabela abaixo formaliza os Itens de Configuração **efetivamente presentes** no repositório em `developer` (`30/11/2026`), substituindo a referência histórica inexistente a `src/persistencia/` (diretório sem arquivos versionados; a persistência reside em `src/dados/`) e incorporando os artefatos criados nas Sprints 5–7:

| Categoria de IC | Localização / Artefatos | Responsável Principal | Controle de Versão / Local |
| --- | --- | --- | --- |
| **IC-01 Código-fonte da aplicação** | [`src/`](../../src/) (`apresentacao/`, `comum/`, `dados/`, `processamento/`, `servico/`) | Equipe por frente (UI, Comum, Banco/Dados, Aquisição/ML, API) | Git (`developer` / `main`) via PR |
| **IC-02 Scripts operacionais e experimentos** | [`scripts/`](../../scripts/) (`analisar_em_lotes.py`, `auditar_datasets.py`, `capturar_responsividade.py`, `comparar_modelos.py`, `conferir_dashboard_base_real.py`, `configurar_pytorch.py`, `demonstrar_pipeline.py`, `diagnosticar_gpu.py`, `medir_desempenho_consultas.py`, `metricas_sprints.py`, `validar_bpsad.py`, `experimentos/`) | ML / Dados / QA / Métricas | Git (`developer`) via PR |
| **IC-03 Suíte de testes e *fixtures*** | [`tests/`](../../tests/) (40 módulos `test_*.py` marcados com `unit`, `integration` e `component`, `conftest.py`, `fixtures/`, [`tests/README.md`](../../tests/README.md)) | QA / Desenvolvedores | Git (`developer` / `main`) + execução no CI |
| **IC-04 Ambiente, dependências e containerização** | [`pyproject.toml`](../../pyproject.toml), `uv.lock`, `.python-version`, [`pytest.ini`](../../pytest.ini), [`Dockerfile`](../../Dockerfile), [`.dockerignore`](../../.dockerignore), [`Makefile`](../../Makefile), [`.env.example`](../../.env.example), [`.env.frontend.example`](../../.env.frontend.example), [`.gitignore`](../../.gitignore) | Infra / Coordenação (`developer`) | Git (`developer`); `uv lock --check` no CI |
| **IC-05 Automação CI e governança de PR** | [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml), [`.github/PULL_REQUEST_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md) | Coordenação / QA | Git (`developer` / `main`; deploy MkDocs em `docs`) |
| **IC-06 Documentação técnica, deploy, métricas e QA** | [`README.md`](../../README.md), [`CHANGELOG.md`](../../CHANGELOG.md), [`docs/`](../README.md) (`auditorias/`, `banco/`, `decisoes/`, `deploy/`, `frontend/`, `gestao/`, `inspecao/`, `metricas/`, `qa/`, `revisao-academica/`) | Coordenação / Frentes técnicas | Git (`developer` via PR) |
| **IC-07 Portal MkDocs e atas** | `mkdocs.yml`, `docs/index.md`, `docs/atas-reuniao/` | Coordenação / Documentação | Branch [`docs`](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/tree/docs) → deploy automático em `gh-pages` |
| **IC-08 Documentos acadêmicos base e entrega v1.2.0** | *Visão* e *Arquitetura* (v1.0.0, v1.1.0 e v1.2.0), além de revisões em `docs/revisao-academica/` | Equipe / PO / Acadêmica | Google Docs compartilhado + PDFs finais publicados conforme Issue `#86` |
| **IC-09 Artefatos ignorados / locais** | `.env`, `data/`, `Datasets/tweetsent.csv` (removido em R-02), `models/*.pkl`, `modelos/*.pkl`, `.venv/`, `.pytest_cache/` | Desenvolvedores (local) | Excluídos por `.gitignore`; **proibido** versionar segredos ou corpora não licenciados |

---

## 2. Política Unificada de Branches, Commits, Proteções e Tags (R-01, R-03 e R-04)

### 2.1 Estrutura e proteções de branches aplicadas (R-01 — 30/11/2026)

As regras abaixo foram aplicadas e verificadas via GitHub API (`gh api`) em **30/11/2026**:

| Branch | Papel vigente | Proteção GitHub ativa (verificada em 30/11/2026) |
| --- | --- | --- |
| **`main`** | Linha estável de release | **Protegida:** `required_status_checks: ["test"]` (`strict: true`), `required_approving_review_count: 1`, `dismiss_stale_reviews: true`, `require_last_push_approval: true`, **`enforce_admins: true`**, **`allow_force_pushes: false`**, `allow_deletions: false` (`bypassForcePushAllowances: 0`). |
| **`developer`** | Branch principal de integração contínua das Sprints | **Protegida:** `required_status_checks: ["test"]` (`strict: true`), `required_approving_review_count: 1`, `dismiss_stale_reviews: true`, `require_last_push_approval: true`, **`enforce_admins: true`**, **`allow_force_pushes: false`**, `allow_deletions: false` (`bypassForcePushAllowances: 0`). |
| **`docs`** | Fonte do site MkDocs Material e atas; dispara deploy para `gh-pages` | **Protegida:** `required_approving_review_count: 1`, `dismiss_stale_reviews: true`, **`enforce_admins: true`**, `allow_force_pushes: false`, `allow_deletions: false` *(sem check Python `test`, pois o workflow `ci.yml` não se aplica à branch MkDocs)*. |
| **`gh-pages`** | Artefato estático gerado por `mkdocs gh-deploy --force` | Branch de saída gerada automaticamente; não editar manualmente. |
| **Branches de trabalho** | Desenvolvimento isolado por issue antes de PR para `developer` (ou `chore/*` para `docs`) | Integração obrigatória via PR preenchido com [`.github/PULL_REQUEST_TEMPLATE.md`](../../.github/PULL_REQUEST_TEMPLATE.md). |

### 2.2 Política unificada de branches, commits e PRs (R-03 — DEF-017, DEF-018, DEF-019)

Esta seção é a **fonte única de verdade** para o repositório (`README.md` e o guia na branch `docs` devem apontar para ela):

1. **Nomenclatura oficial de branches:**
   - `feat/<escopo-ou-issue>` — nova funcionalidade (ex.: `feat/issue-113-filtro-assunto`);
   - `fix/<escopo-ou-issue>` — correção de defeito (ex.: `fix/compatibilidade-gpu-pytorch`);
   - `test/<escopo-ou-issue>` — testes e validações QA (ex.: `test/issue-112-t05-marcadores`);
   - `chore/<escopo-ou-issue>` — infraestrutura, manutenção, deploy e portal MkDocs (ex.: `chore/dockerfile-deploy-api`);
   - `docs-<escopo-ou-issue>` — documentação na branch `developer` *(usa hífen e nunca `docs/` devido à colisão técnica no Git com `refs/heads/docs`)*.
2. **Padrão oficial de commits (Conventional Commits):**
   - Formato: `<tipo>(<escopo-opcional>): <descrição curta no imperativo> (#<issue>)`
   - Tipos permitidos: `feat`, `fix`, `docs`, `chore`, `test`, `refactor`, `ci`.
   - Proibido usar múltiplos tipos separados por vírgula ou mensagens sem prefixo.
3. **Pull Requests e revisões:**
   - Toda alteração entra via PR direcionado à `developer` (ou à `docs` para o portal MkDocs); promoção para `main` ocorre apenas em marcos de release.
   - Exige-se CI verde (job `test`), pelo menos **1 aprovação (`APPROVED`)** de outro integrante (`enforce_admins: true`) e preenchimento do template de PR (incluindo seção *Evidência de Falha* em PRs `fix`).
   - PRs em andamento ou com restrição de aceite devem ser abertos como **Draft PR**.
4. **Exceções autorizadas:** commits de merge gerados pelo GitHub e commits iniciais de criação do repositório; qualquer outra exceção deve ser registrada na Seção 3.5.

### 2.3 Tags de encerramento por Sprint (R-04 — DEF-021)

Mapeamento dos commits de encerramento em `origin/developer` com base nas datas efetivas registradas em [`PLANEJAMENTO_E_REPLANEJAMENTOS.md`](PLANEJAMENTO_E_REPLANEJAMENTOS.md) (Quadro 1):

| Tag | Commit alvo (`developer`) | Data efetiva | Referência de encerramento |
| --- | --- | --- | --- |
| `sprint-1` | `5781253` | 03/11/2026 | PR `#42` (`fix/sprint-1-homologacao`) — fechamento da Sprint 1 no prazo estendido |
| `sprint-2` | `a57ed8d` | 10/11/2026 | PR `#74` (`feat/integrar-classificador`) — fechamento tardio da Sprint 2 após Replanejamento 1 |
| `sprint-3` | `b30c518` | 09/11/2026 | PR `#73` (`docs-pc1-documentacao-consolidada`) — fechamento da Sprint 3 e entrega do PC1 |
| `sprint-4` | `229c159` | 14/11/2026 | PR `#89` (`feat/issue-85-avaliacao-bertweet`) — fechamento das issues da Sprint 4 |
| `sprint-5` | `0ce9b71` | 15/11/2026 | PR `#99` (`reorganizacao-documentacao`) — fechamento da Sprint 5 no prazo |
| `sprint-6` | `624946a` | 24/11/2026 | PR `#109` (`feat/issue-103-refinar-bertweet`) — fechamento da Sprint 6 |
| `sprint-7` | `8df115c` | 30/11/2026 | PR `#145` (`docs-issue-112-matriz-rastreabilidade`) — último merge antes do fechamento do marco da Sprint 7 |
| `v1.0.0` | *(a definir na release)* | 30/11/2026 | Criar na `main` após promoção `developer → main` e aceite formal da PO |

As tags anotadas `sprint-1` a `sprint-7` estão **publicadas no repositório remoto (`origin`)** e verificadas via `git ls-remote --tags origin` (apontando exatamente para os commits acima). **Não** devem ser recriadas ou movidas.

Procedimento usado no fechamento final (`sprint-7`, criada em 30/11/2026 com autorização da PO) e reservado para a `v1.0.0`:

```bash
# Após merge final da Sprint 7 na developer:
git tag -a sprint-7 <SHA_DEVELOPER_FINAL> -m "Encerramento Sprint 7 (30/11/2026)"
git push origin sprint-7

# Após promoção developer -> main aprovada pela PO:
git tag -a v1.0.0 <SHA_MAIN_RELEASE> -m "Release v1.0.0 — SentIA (Grupo Liskov)"
git push origin v1.0.0
```

### 2.4 Divergência entre o plano original e a prática vigente

No *Documento de Arquitetura v1.0.0* (pp. 16 e 28), o grupo previa `requirements.txt` e Pull Requests direcionados diretamente à `main`. Após o replanejamento iniciado entre **29/10 e 02/11/2026** (PR `#34`) e consolidado antes do PC1 (PRs `#48` e `#69`), a política real migrou para:

- **`developer` como eixo de integração** (deixando `main` congelada em `02/11`);
- **`uv` + `pyproject.toml` + `uv.lock`** com Python fixado em `.python-version` (`3.11`), em vez de `requirements.txt`;
- **Conventional Commits** no padrão `<tipo>(<escopo-opcional>): <descrição>` (`feat`, `fix`, `docs`, `chore`, `test`, `refactor`, `ci`);
- **Workflow único de CI (`.github/workflows/ci.yml`)** disparado em `push` para `main`/`developer` e em todo `pull_request`, rodando:
  1. `uv sync --locked`
  2. `uv lock --check`
  3. `uv run ruff check src/apresentacao tests/test_painel_*.py`
  4. `uv run ruff check --isolated --select F,E9 .`
  5. `uv run pytest -ra --cov=src --cov-report=term-missing` (com serviço `mongo:7` e `MONGODB_URI_TESTE=mongodb://127.0.0.1:27017`).

---

## 3. Auditoria de Cumprimento das Políticas (Critério *ii* do Quadro 5 — GC)

Os dados a seguir foram extraídos diretamente de `git log origin/developer`, da lista completa de 45 Pull Requests (`#15` a `#91`) no corte pré-inspeção de **14/11/2026** *(com nota de atualização pós-merge relativa aos PRs `#90`, `#91`, `#92` e `#94`)* e da API de proteção de branches do GitHub.

### 3.1 Conformidade de Commits (Critério *ii*)

- **Universo auditado (corte `1723a7d`):** 95 commits não-merge no histórico de `origin/developer`.
- **Aderentes ao padrão Conventional Commits:** **88 de 95 (`92,6%`)** seguem rigorosamente `feat|fix|docs|chore|test|refactor|ci...`.
- **Exceções observadas (7 de 95):**
  - 2 commits iniciais do repositório em `07/09/2026` (`87ad596 Initial commit`, `e72a609 Initialize developer`);
  - 4 commits iniciais de funcionalidades sem prefixo convencional (`e056f42`, `3af20a4`, `844265c`, `63f3ce5`);
  - 1 commit de consolidação com dois tipos separados por vírgula (`ab2ddbe docs,test: ...`, seguido pelo padrão nos commits posteriores).

### 3.2 Conformidade de Pull Requests, Revisões e CI (Critério *ii*)

| Indicador Auditado | Resultado Observado | Interpretação Técnica / Risco de Governança |
| --- | --- | --- |
| **Total de PRs analisados no corte (`#15`–`#91`)** | **45 PRs** (`38 MERGED`, `3 CLOSED`; no corte inicial havia `4 OPEN`: `#83`, `#89`, `#90`, `#91` — após o corte, `#90`, `#91`, `#92` e `#94` foram **`MERGED`** na `developer`, restando `#83` e `#89` `OPEN` contra `developer` e `#93` `OPEN` contra `docs`) | Todo código relevante ingressou por PR; não foram identificados commits diretos fora de PRs após 02/11. |
| **CI na ponta atual da `developer` (`1723a7d`)** | **`SUCCESS`** (run [`43503741871`](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/actions/runs/43503741871), job `132155891920`, `mongo:7`) | Suíte completa e lint aprovados no corte (`814 passed, 0 skipped, 93% cobertura` conforme relatório QA). |
| **PRs com `APPROVED` ativo antes do merge** | **5 de 38** `MERGED` no total; **4 de 28** direcionados à `developer` (`#65`, `#69`, `#71`, `#76`, além de `#15` na `main`) | **Achado relevante de GC:** em 24 dos 28 merges para `developer`, o merge ocorreu sem aprovação formal `APPROVED` vigente na interface do GitHub (`#72` e `#73` perderam aprovação por `dismiss_stale_reviews` após sync). |
| **Bypass administrativo (`enforce_admins: false`)** | **`enabled: false`** em `developer` e `main` | Permitiu ao mantenedor (`Figueirin`) concluir **13 merges de PRs de outros autores** sem clicar em *Approve* e **11 merges próprios** sem revisão externa registrada (acelerando a entrega na semana do PC1 e pós-PC1, mas enfraquecendo a rastreabilidade de dupla revisão prevista na DoD). |
| **Status check obrigatório na regra de proteção** | `strict: true`, porém **`checks: []` e `contexts: []`** | A proteção pede branch atualizada se houver check exigido, mas **nenhum job específico (`test`) está listado como obrigatório** na configuração do GitHub. |
| **Uso do Template de PR** | Adotado após PR `#69` (09/11) | PRs antigos (`#15–#48`) anteriores à criação do template são heterogêneos; PRs recentes (`#69+`, `#81`, `#89`, `#90`, `#91`) seguem o template. |
| **Nomenclatura de branches** | Majoritariamente aderente após 02/11 (`feat/*`, `fix/*`, `chore/*`, `inspecao/*`) | Exceções legadas mantidas no histórico: `Datasets`, `xfetch`, `feature/config-mongodb-pymongo`, `issue-2-csv-importer`. |

### 3.3 Desvio específico documentado: Merge prematuro do PR `#81`

O **PR `#81`** (`feat/pesquisa-hibrida-admin → developer`, autoria `Cliciah`, ajustes `Brenowr`, merge em `1723a7d` por `Figueirin` em `13/11/2026T20:40:34Z`) apresenta três fatos objetivos que devem ser expostos com transparência na inspeção:

1. **Aviso explícito no corpo do PR:** a primeira frase registrava **`"**Não mesclar ainda.**"`**, explicando que faltavam abrir a *issue* correspondente, definir o limite financeiro de uso do XFetch, validar o critério de relevância da busca e obter **aceite da PO**.
2. **Condição de merge no GitHub:** o workflow de CI estava verde (`43503741871`), mas `reviewDecision` permanecia `REVIEW_REQUIRED` com zero revisões (`reviews: []`), sendo o merge executado via prerrogativa administrativa (`enforce_admins: false`).
3. **Conduta adotada neste dossiê:** o código de `src/servico/pesquisa.py` existe no corte `1723a7d` e compõe a base testada, porém é tratado explicitamente como **incremento experimental integrado antes da homologação**, sem presunção de aceite da PO e sem reversão unilateral sem decisão formal da equipe/PO.

### 3.4 Privacidade, segredos e integridade de artefatos

- **Segredos:** [`.env.example`](../../.env.example) contém apenas chaves vazias e valores padrão seguros (`mock`); `.gitignore` impede commit de `.env`, `data/` e `*.pkl`. Nenhuma credencial do MongoDB Atlas, hash de senha administrativa real ou `XFETCH_API_KEY` está versionada na árvore atual.
- **Corpora externos:** o arquivo legado `Datasets/tweetsent.csv` foi auditado e removido da árvore ativa (pendência de licença documentada na issue `#3` e em [`docs/tweetsentbr.md`](../tweetsentbr.md)). Os 5 arquivos de demonstração em `Datasets/datasets_demo/` continuam versionados como exceção registrada (**EX-06**, Seção 3.5).
- **Dados acadêmicos pessoais (LGPD):** os PDFs de Visão e Arquitetura (`v1.0.0`, `v1.1.0` e `v1.2.0`) e o `GQM v3.0`, publicados em `docs/documentos/` na branch `docs`, trazem nome e matrícula dos integrantes. A equipe decidiu mantê-los assim, como identificação usual de trabalho acadêmico. Nenhum outro dado pessoal (CPF, e-mail ou telefone) aparece nesses PDFs *(verificado nos 7 arquivos publicados em `origin/docs:docs/documentos/`)*. No histórico Git da branch `developer`, os PDFs originais com anotações docentes permanecem fora da árvore (detalhado em [`REGISTRO_PRE_INSPECAO.md`](../inspecao/REGISTRO_PRE_INSPECAO.md)).

### 3.5 Registro Formal de Exceções às Políticas de GC (R-06 — DEF-026 a DEF-029)

Auditoria consolidada em `origin/developer` @ `70c6aeb` (**30/11/2026**), complementada pela revisão da PO no PR `#141`, distinguindo **exceções justificadas**, **desvios documentados** e **violações históricas** *(as proteções técnicas aplicadas em 30/11/2026 têm efeito exclusivamente prospectivo e não regularizam retroativamente merges anteriores)*:

| ID | Data | Artefato afetado | Regra excepcionada | Justificativa comprovada | Impacto | Situação | Ação corretiva / recomendação |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **EX-01** | 09/11/2026 | 9 commits em `origin/developer` (`1cd636e`, `4507aac`, `c338a18`, `69eb6f1`, `5985b3d`, `ea6a741`, `12923ff`, `0f50ad3`, `b7372d6`) via PRs `#65`, `#69`, `#73` | Autoria nominal do integrante no metadado Git | Sessões assistidas por agente de código (`Codex <codex@openai.com>`) na estabilização do PC1; todos seguiram Conventional Commits e passaram por PR/CI. | Baixo (rastreabilidade de autoria nominal reduzida no `git log`, mas preservada nos PRs). | **Exceção justificada** (encerrada em 10/11). | Manter sempre `user.name`/`user.email` do integrante operador em commits futuros. |
| **EX-02** | 07/09 a 29/11/2026 | 11 commits não-merge em `origin/developer`: 2 iniciais (`87ad596`, `e72a609`), 1 composto (`ab2ddbe`) e 8 sem prefixo (`e056f42`, `3af20a4`, `844265c`, `63f3ce5`, `0edfbe9`, `85d9981`, `9b40df2`, `7614a9b`) | Padrão Conventional Commits (Seção 2.2) | 2 commits iniciais do repositório são exceção padrão; os demais ocorreram antes da unificação formal da política (R-03), sem quebra de CI. | Baixo (padronização de leitura do histórico). | **Desvio histórico documentado** (sem reescrita destrutiva). | Política unificada na Seção 2.2 e exigida na revisão obrigatória de PRs (R-01). |
| **EX-03** | 02/11 a 13/11/2026 | Corte histórico de 14/11: 24 de 28 PRs mesclados em `developer` sem aprovação `APPROVED` ativa, incluindo PR `#81` (com aviso "Não mesclar ainda") | Revisão obrigatória por par diferente do autor / `enforce_admins` | `enforce_admins` estava desabilitado (`false`) durante a semana do PC1 e pós-PC1, permitindo merges administrativos sem aprovação formal na UI do GitHub. | Médio/Alto (enfraqueceu a barreira de dupla revisão e permitiu merge prematuro do `#81`). | **Violação histórica registrada** *(não regularizável retroativamente; proteções corrigidas apenas prospectivamente em 30/11/2026)*. | Proteções `enforce_admins: true`, `reviews: 1`, check `test` e `allow_force_pushes: false` ativadas em 30/11/2026 para PRs futuros (R-01); adotar *Draft PR* quando houver restrição de merge. |
| **EX-04** | 02/11 a 29/11/2026 | Branches remotas não mescladas em `developer` (`chore/dockerfile-deploy-api`, `feat/issue-113-filtro-assunto`, `feat/issue-21-api-analises`, `feat/pages`, `feat/sentia-modelo`) + 19 branches já mescladas + nomes legados (`Datasets`, `xfetch`, `Pr_110`, `Pr_112`) | Limpeza pós-merge e nomenclatura oficial de branches | Replanejamentos e incorporação de alterações por branches substitutas; manutenção temporária para preservar rastreabilidade durante a Sprint 7. | Baixo (poluição visual de refs remotas). | **Desvio operacional em regularização**. | Limpar branches abandonadas/mescladas após fechamento da Sprint 7 com ciência dos autores. |
| **EX-05** | 23/11 a 30/11/2026 *(anterior à ativação de R-01 em 30/11/2026)* | 13 PRs pós-inspeção mesclados em `developer` sem aprovação (`APPROVED`), detalhados na tabela abaixo: `#109`, `#114`, `#115`, `#116`, `#126`, `#127`, `#128`, `#129`, `#133`, `#135`, `#137`, `#138` e `#139` | Revisão obrigatória por par diferente do autor / `enforce_admins` | **Origem:** revisão da PO no PR `#141`, conferida com `gh pr view` em 30/11/2026: nenhum dos 13 PRs teve aprovação (o `#135` teve só um comentário) e todos foram mesclados por `Figueirin`; 4 deles pelo próprio autor (`#133`, `#135`, `#137` e `#139`), e 2 cerca de 2 minutos após a abertura (`#129` e `#139`). Todas as ocorrências aconteceram antes da ativação de `enforce_admins: true` em 30/11/2026. | Médio/Alto (reincidência de integrações sem barreira técnica de aprovação prévia nas Sprints 6 e 7). | **Violação histórica registrada** *(não regularizável retroativamente; proteções aplicadas apenas prospectivamente em 30/11/2026)*. | Barreira técnica ativa prospectivamente a partir de 30/11/2026 (`enforce_admins: true`, `reviews: 1`, check `test`, `allow_force_pushes: false`), impedindo novos merges sem aprovação de par. |
| **EX-06** | 11/11/2026 (registrada em 30/11/2026) | 5 arquivos de demonstração em `Datasets/datasets_demo/` (`tweetsent_demo_1.csv` a `tweetsent_demo_5.csv`, cerca de 260 KB, amostras do TweetSentBR), adicionados no commit `82ad303` | Não versionar corpus externo sem licença confirmada (Seção 3.4) | Decisão da PO no aceite da issue `#110` (30/11/2026): os arquivos não são lidos pelo código nem pelos testes, servem só como exemplo de entrada para demonstração, e removê-los no último dia não muda o produto. | Baixo (amostra pequena; a licença do TweetSentBR segue pendente na issue `#3`). | **Exceção aceita pela PO**. | Remover os arquivos ou confirmar a licença quando a issue `#3` for resolvida. |

**Detalhamento do EX-05** (conferido com `gh pr view` em 30/11/2026; horários em UTC):

| PR | Autor | Aberto | Mesclado (por `Figueirin`) | Revisões |
| --- | --- | --- | --- | --- |
| `#109` | `Ricardo-909-Leal` | 23/11 04:34 | 24/11 16:25 | nenhuma |
| `#114` | `Cliciah` | 25/11 22:06 | 25/11 22:54 | nenhuma |
| `#115` | `Gabriel-Ma7os` | 26/11 00:35 | 26/11 01:39 | nenhuma |
| `#116` | `Ricardo-909-Leal` | 26/11 01:54 | 26/11 12:41 | nenhuma |
| `#126` | `Cliciah` | 28/11 23:03 | 28/11 23:24 | nenhuma |
| `#127` | `Cliciah` | 29/11 02:52 | 29/11 21:24 | nenhuma |
| `#128` | `Cliciah` | 29/11 10:28 | 29/11 21:06 | nenhuma |
| `#129` | `Gabriel-Ma7os` | 29/11 21:28 | 29/11 21:30 | nenhuma |
| `#133` | `Figueirin` | 30/11 02:15 | 30/11 02:19 | nenhuma |
| `#135` | `Figueirin` | 30/11 02:33 | 30/11 02:44 | 1 comentário, sem aprovação |
| `#137` | `Figueirin` | 30/11 03:20 | 30/11 03:44 | nenhuma |
| `#138` | `MariaEduarda-jg` | 30/11 03:22 | 30/11 03:54 | nenhuma |
| `#139` | `Figueirin` | 30/11 03:42 | 30/11 03:44 | nenhuma |

---

## 4. Situação das Ações de Regularização de GC (30/11/2026)

1. **R-01 — Proteção de branches (`developer`, `main` e `docs`):** **aplicada integralmente em 30/11/2026** via GitHub API (`contexts: ["test"]`, 1 aprovação obrigatória, `enforce_admins: true`, `allow_force_pushes: false` e `allow_deletions: false` em `developer` e `main`; 1 aprovação, `enforce_admins: true`, `allow_force_pushes: false` e `allow_deletions: false` em `docs`). *Pendência humana restante:* anexar captura de tela de PR bloqueado sem aprovação na issue `#110`.
2. **R-02 — Remoção de `Datasets/tweetsent.csv`:** **concluída** (PR `#131`, `git ls-files Datasets/` não lista CSV).
3. **R-03 — Política unificada de commits e branches:** **implementada em `developer`** (Seção 2.2 + `README.md`). *Pendência:* apontar o guia na branch `docs` para esta seção via PR na branch `docs` e obter aprovação da equipe.
4. **R-04 — Tags por Sprint:** **`sprint-1` a `sprint-7` publicadas no remoto (`origin`) e verificadas** (Seção 2.3); `v1.0.0` reservada para a release na `main`, após aceite da PO.
5. **R-05 — Catálogo de ICs:** **atualizado** (Seção 1), removendo a referência inexistente a `src/persistencia/`.
6. **R-06 — Registro de exceções:** **concluído** (Seção 3.5).
7. **R-08 — Revisão fixa do modelo BERTweet:** **concluída** (PR `#115`).
8. **Sincronização `developer → main`:** planejada para o encerramento da Sprint 7, após aprovação das pendências pela PO.
