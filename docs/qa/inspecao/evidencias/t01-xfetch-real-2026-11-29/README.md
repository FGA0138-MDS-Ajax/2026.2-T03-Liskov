# Evidência complementar — Issue #112 / T-04 / caso T01 com XFetch real

**Data da execução:** 29/11/2026
**Responsável:** Breno
**Issue:** [#112 — Execução e registro dos testes para a documentação final](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/112)
**Tarefa:** T-04 — executar T01 usando o XFetch real
**Caso de teste:** T01 — aquisição de dados

## 1. Objetivo e escopo

Registrar uma chamada real ao serviço XFetch, sem expor a credencial, e consolidar os resultados automatizados e verificações executados na mesma etapa de QA.

A chamada externa foi deliberadamente limitada a **uma página** e **um registro solicitado**. O resultado retornado foi normalizado pelo adaptador do projeto. A chave de API não foi incluída no comando nem na saída.

Esta evidência complementa a inspeção original de 14/11/2026. Não substitui nem reescreve os resultados históricos daquela inspeção.

## 2. Execução real do XFetch

Comando executado:

```powershell
uv run python -c "from src.processamento.aquisicao.xfetch import buscar_tweets_xfetch; r = buscar_tweets_xfetch('termo de teste lang:pt', quantidade=1, limite_por_pagina=1, max_paginas=1); print({'quantidade': len(r), 'fonte': sorted({x['fonte'] for x in r}), 'campos': sorted(r[0].keys()) if r else []})"
```

Saída observada:

```python
{'quantidade': 1, 'fonte': ['X'], 'campos': ['data_publicacao', 'fonte', 'id_origem', 'metadados', 'rotulo_original', 'rotulo_padronizado', 'texto_original']}
```

**Resultado da chamada:** PASS técnico da chamada real controlada. Uma requisição limitada a uma página solicitou e retornou um registro de origem X; o adaptador entregou os campos normalizados listados acima.

A chamada não foi repetida apenas para gerar um segundo log, evitando consumo adicional. O arquivo `xfetch-real.log` é uma transcrição estruturada do comando e da saída desta execução já realizada, não uma nova chamada nem um log bruto capturado em tempo real.

## 3. Testes automatizados

### 3.1 Suíte específica do XFetch

Comando:

```powershell
uv run pytest tests/test_xfetch.py -v
```

Resultado:

- **58 testes aprovados**
- **0 falhas**
- Duração: **0,25 s**

A suíte valida normalização, parâmetros, paginação, remoção de duplicados, validações, respostas inválidas, erros HTTP, timeout e proteção contra exposição de dados sensíveis.

Os testes automatizados substituem o HTTP por respostas controladas; portanto, não devem ser confundidos com a chamada real descrita na seção 2.

Log: [`test_xfetch.log`](test_xfetch.log).

### 3.2 Suíte completa

Comando:

```powershell
uv run pytest -ra --cov=src --cov-report=term-missing
```

Resultado:

- **1.241 testes coletados**
- **1.053 aprovados**
- **188 ignorados (skipped)**
- **0 falhas**
- **0 erros**
- **9 avisos**
- Duração: **170,06 s**
- Cobertura de `src`: **91%** — 4.096 instruções, 359 não cobertas

Os 188 testes ignorados dependiam de MongoDB de teste/local, que estava indisponível durante esta execução. Eles são registrados como `SKIP`, não como aprovação. Assim, esta execução não comprova os cenários de integração que exigem MongoDB disponível.

Log completo: [`suite-completa.log`](suite-completa.log).

## 4. Verificações estáticas e de dependências

| Verificação | Comando | Resultado |
|---|---|---|
| Ruff — apresentação e testes de painéis | `uv run ruff check src/apresentacao tests/test_painel_*.py` | PASS — `All checks passed!` |
| Ruff — verificações gerais F/E9 | `uv run ruff check --isolated --select F,E9 .` | PASS — `All checks passed!` |
| Consistência do lockfile | `uv lock --check` | PASS — código de saída 0; 139 pacotes resolvidos |

Logs: [`ruff-paineis.log`](ruff-paineis.log), [`ruff-geral.log`](ruff-geral.log) e [`uv-lock.log`](uv-lock.log).

No PowerShell, a mensagem de resolução do `uv lock --check` foi encaminhada como saída de erro nativa, mas o código de saída verificado imediatamente após o comando foi **0**. O resultado é registrado como PASS.

## 5. Limite de gasto e governança

A execução real foi limitada operacionalmente a uma chamada, uma página e um registro solicitado. Não foi incluída chave de API nem texto bruto de publicação nesta documentação.

**Ressalva de comprovação financeira:** os documentos de governança consultados ainda registram como pendente a definição do teto financeiro e operacional do XFetch, incluindo valor/unidade autorizados, responsável pela credencial, frequência e bloqueio ao exceder. Ver PO-06 em `docs/revisao-academica/DECISOES_PENDENTES_PO.md` e o registro correspondente em `docs/inspecao/PLANO_REGULARIZACAO.md`.

Por isso, esta evidência comprova o uso mínimo controlado descrito acima, mas **não afirma um valor monetário ou número de créditos debitados nem certifica auditoria do consumo contra um teto formal aprovado**. Para declarar essa conformidade financeira, deve existir referência explícita à decisão/limite aprovado e, quando aplicável, comprovante de consumo do provedor.

## 6. Alcance e limitações

Esta execução comprova:

- que uma chamada real ao XFetch foi realizada;
- que a chamada limitada retornou um registro de origem X;
- que o adaptador entregou os campos normalizados esperados;
- que a suíte automatizada específica do XFetch passou;
- que a suíte completa, Ruff e verificação do lockfile terminaram sem falhas de teste ou de lint.

Esta execução **não** comprova:

- persistência do registro em MongoDB real;
- deduplicação real entre consultas distintas armazenadas no banco;
- classificação desse registro com pesos reais do BERTweet;
- fluxo ponta a ponta navegador → API → XFetch → BERTweet → MongoDB;
- homologação de produção, desempenho ou qualidade preditiva do modelo;
- conformidade financeira auditada contra um teto formal enquanto a decisão de orçamento permanecer sem valor/unidade aprovada e sem evidência do consumo.

## 7. Resultado para a tarefa T-04

**Resultado técnico:** PASS da chamada real controlada ao XFetch e das verificações automatizadas/estáticas registradas.

**Ressalva:** a confirmação documental do teto financeiro D-09 não pode ser inferida apenas do limite local de uma página/um registro. A pendência de governança PO-06 deve permanecer visível até que haja valor/unidade e autorização formal referenciáveis.

**Situação da Issue #112:** esta evidência atende à parte executável atribuída a T-04, mas não conclui as demais tarefas da issue. A Definition of Done geral ainda depende de revisão do PR por outro integrante e aceite da Product Owner na própria issue.

## 8. Arquivos de evidência

- [`xfetch-real.log`](xfetch-real.log) — transcrição estruturada da chamada real já executada; não repetir a chamada para gerar este arquivo.
- [`test_xfetch.log`](test_xfetch.log) — execução da suíte específica do XFetch.
- [`suite-completa.log`](suite-completa.log) — execução da suíte completa e cobertura.
- [`ruff-paineis.log`](ruff-paineis.log) — Ruff para apresentação e testes de painéis.
- [`ruff-geral.log`](ruff-geral.log) — Ruff geral com seletores F/E9.
- [`uv-lock.log`](uv-lock.log) — verificação do lockfile.