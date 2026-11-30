# Registro e análise de métricas

Data de coleta da parte histórica: **14/11/2026**. A análise por Sprint, logo abaixo, é de **30/11/2026**, com as sete Sprints encerradas. Base B: `developer`,
`1723a7d62d55fa98fbf6eaf5cc9da80650dbe920`, conferida por `git fetch origin`.
Registros abaixo distinguem execução auditada, declaração histórica e proposta.
Fórmulas, limites e cadência futura: [plano GQM](PLANO_GQM_VIGENTE.md).

## Análise por Sprint (atualizado em 30/11/2026, #111, M-03)

Números de [`velocidade_equipe.csv`](velocidade_equipe.csv), gerados pelo M-01 a partir do histórico de milestones
do GitHub (retrato de 30/11/2026, depois do fechamento do marco da Sprint 7). A unidade é a **issue concluída por Sprint** (D-14); as regras e as faixas estão
no [plano GQM](PLANO_GQM_VIGENTE.md), Q2.1 a Q2.3. Defeitos, cobertura e débito técnico (M-02) estão em
[Qualidade por Sprint](#qualidade-por-sprint-m-02).

**Quadro 1 — Resumo das Sprints**

| Sprint | Comprometidas | Concluídas | Cumprimento | Faixa | Pontualidade | Variação contra a média | Carry-over |
|---|---|---|---|---|---|---|---|
| 1 | 4 | 4 | 100% | adequada | 100% | N/D (sem 3 Sprints anteriores) | — |
| 2 | 10 | 10 | 100% | adequada | 0% | N/D | — |
| 3 | 2 | 2 | 100% | adequada | 0% | N/D | — |
| 4 | 5 | 5 | 100% | adequada | 0% | −6,2% | — |
| 5 | 7 | 6 | 85,7% | atenção | 100% | +14,3% | #26 |
| 6 | 12 (1 antecipada) | 7 | 63,6% | desvio | 42,9% | +29,6% | #26, #30, #31, #32 |
| 7 | 13 | 13 | 100% | adequada | 100% | +129,4% | — |

Fonte: `docs/metricas/velocidade_equipe.csv`, retrato do GitHub de 30/11/2026 (`docs/metricas/dados/github-2026-11-30.json`), com todos os marcos fechados.

**Leitura geral.** Nenhuma Sprint ficou abaixo de −20% da média, então o gatilho de replanejamento por queda de
entrega (Q2.1) não disparou. O problema do projeto não foi o volume entregue, e sim o **prazo**: nas Sprints 2 a
4, todas as issues fecharam depois do prazo do milestone, sem trocar de milestone. O cumprimento de 100% nessas
Sprints esconde o atraso, e foi por isso que a pontualidade entrou como medida separada. A partir da Sprint 5, o
atraso passou a aparecer como carry-over explícito. A variação de +129,4% da Sprint 7 não indica
mais capacidade: a Sprint somou as quatro issues herdadas da Sprint 6, a entrada da #113 e da #120 durante a
Sprint e as issues da entrega final.

### Sprint 1 (prazo do milestone: 03/11)
- **Números:** 4 de 4 concluídas, todas até o prazo estendido.
- **Desvio:** o período da Visão era 13/10 a 19/10. O prazo foi estendido para 03/11 no Replanejamento 1 (29/10),
  quando o fluxo trocou o treinamento próprio pelo BERTweet pré-treinado.
- **Decisão:** estender as Sprints 1 e 2 até 03/11 e usar a `developer` como branch de integração.

### Sprint 2 (prazo: 03/11)
- **Números:** 10 de 10 concluídas, nenhuma até o prazo; a última fechou em 10/11, 7 dias depois.
- **Desvio:** a preparação dos textos (stopwords, radicais e TF-IDF) deixou de fazer parte do fluxo principal
  (ADR-001), e as issues foram reescritas para o BERTweet, o que atrasou o fechamento.
- **Decisão:** manter o texto inteiro na entrada do BERTweet (ADR-001, D-12), deixar o TF-IDF só como baseline e
  antecipar a base do MongoDB e do Streamlit (#11 a #14).

### Sprint 3 (prazo: 02/11)
- **Números:** 2 de 2 concluídas em 09/11, 7 dias depois do prazo.
- **Desvio:** o milestone foi criado no próprio dia do prazo, já como replanejamento; a avaliação do modelo
  dependia da troca para o BERTweet.
- **Decisão:** reabrir a avaliação por classe no BPSAD na #85, porque a acurácia sozinha não explicava o resultado.

### Sprint 4 (prazo: 09/11)
- **Números:** 5 de 5 concluídas, nenhuma até o prazo; a última fechou em 14/11. Variação de −6,2% contra a média,
  dentro da faixa.
- **Desvio:** o PC1 (09/11) foi apresentado com o painel em modo de demonstração; a persistência e a API só
  entraram na `developer` entre 10 e 13/11.
- **Decisão:** organizar o backlog em épicos, criar a área do Administrador com login (#57 a #61) e integrar o
  backend logo depois do PC1 (Replanejamentos 2 e 3).

### Sprint 5 (prazo: 16/11)
- **Números:** 6 de 7 concluídas (85,7%, atenção), todas até o prazo; a #60, planejada na Sprint 6, foi entregue
  antes. Carry-over: #26.
- **Desvio:** a validação das consultas (#26) não terminou. A pesquisa híbrida (PR #81) entrou na `developer` sem
  issue, sem limite de gasto e sem aceite.
- **Decisão:** passar a #26 adiante e exigir issue, limite de gasto do XFetch e aceite da PO antes de integrar
  funcionalidades novas (resolvido depois pela D-09 e pela #120).

### Sprint 6 (prazo: 23/11)
- **Números:** 7 de 11 concluídas (63,6%, desvio), 3 até o prazo (42,9%). Carry-over: #26, #30, #31 e #32.
  Variação de +29,6% contra a média, porque a Sprint teve mais issues, mas também mais carry-over.
- **Desvio:** a Sprint recebeu o uso da GPU (#102) e o ajuste fino do BERTweet (#103) além do planejado, e as
  validações (#26, #31 e #32) ficaram para depois das entregas de tela.
- **Decisão (reunião de 23/11, ata 3):** ratificar as decisões D-01 a D-15; contar o progresso por issues (D-14);
  criar as issues de reparo da inspeção (#110 a #112); manter o modelo original na API (D-03); e, pela faixa de
  desvio, reduzir o compromisso novo da Sprint 7 ao que a entrega exige.

### Sprint 7 (prazo: 30/11)
- **Números:** **13 de 13 concluídas (`100%`, adequada)**, todas dentro do prazo (pontualidade `100%`): `#26`, `#30`, `#31`, `#32`, `#62`, `#63`, `#86`, `#110`, `#111`, `#112`, `#113`, `#120` e `#121`. As últimas a fechar, em 30/11, foram as da entrega final (`#86` e `#110` a `#112`). O marco foi fechado em 30/11, e a tag `sprint-7` aponta para o commit `8df115c` (PR `#145`). O burndown mostra o escopo crescendo de 11 para 13 issues em 26/11, com a entrada da `#113` e da `#120`.
- **Desvio:** as decisões de 25 a 27/11 (busca do Usuário no X, painel de alta fidelidade, tema escuro e evolução) entraram durante a Sprint; a reunião de 27/11 não aconteceu e passou para 28/11.
- **Decisão e fechamento:** o deploy em nuvem (`#62`: Streamlit Community Cloud + Railway + MongoDB Atlas), a validação integrada (`#32`, T14–T17), a medição de desempenho `< 2 s` (T-08, `99,75%` em até 2 s, PR `#138`) e o teste de usabilidade (`#63`, Métrica 3.1: `100%` em 15/15 tarefas) foram entregues e registrados. Permanecem explicitamente como **`N/D`** (sem fabricação de dados): **M3 temporal** (sem duas avaliações consecutivas comparáveis), **concordância O3/Q2** (sem medição suficiente) e **lote de 50 textos em até 2 minutos** (sem protocolo de medição executado). As issues da entrega final (`#86`, `#110`, `#111`, `#112`) foram fechadas em 30/11, com revisão por pares e aceite da PO.

## Qualidade por Sprint (M-02)

Números de [`qualidade_por_sprint.csv`](qualidade_por_sprint.csv), gerados pelo mesmo script do M-01 a partir do
retrato de 30/11/2026. As regras estão no [plano GQM](PLANO_GQM_VIGENTE.md), Q3.2 e Q3.4:

- um **defeito** é um PR de correção integrado (título com `fix` ou "corrige") ou um item do
  [registro de defeitos](../qa/inspecao/DEFEITOS_E_CORRECOES.md); PR do tipo `docs` que corrige texto (como o
  `#143`) não é defeito do produto e fica fora da conta;
- ele foi **corrigido na revisão** quando o PR de correção mirava a branch da própria funcionalidade (o defeito
  não chegou à `developer`), e **após a integração** quando mirava a `developer` ou a `main`;
- a **cobertura** é a da última CI verde da `developer` até o fim do prazo da Sprint.

O repositório nunca usou o rótulo `bug`, e o GQM proíbe rotular issues antigas para fabricar uma série. Por isso a
contagem usa os PRs de correção, que têm data e autoria registradas.

**Quadro 2 — Defeitos e cobertura por Sprint**

| Sprint | Defeitos | Na revisão | Após a integração | Defeitos por issue concluída | Cobertura de `src` | Linhas de `src` | Testes aprovados na CI | PRs de correção |
|---|---|---|---|---|---|---|---|---|
| 1 a 3 (até 03/11) | 2 | 0 | 2 | 0,12 | 96% | 472 | 145 | #36, #42 |
| 4 | 7 | 5 | 2 | 1,40 | 94% | 1.601 | 538 | #45, #46, #55, #56, #67, #68, #71 |
| 5 | 3 | 1 | 2 | 0,50 | 93% | 3.176 | 837 | #77, #87, #88 |
| 6 | 0 | 0 | 0 | 0,00 | 93% | 3.434 | 913 | — |
| 7 | 1 | 0 | 1 | 0,08 | 92% | 4.096 | 1.024 | #115 |

Fonte: `docs/metricas/qualidade_por_sprint.csv`; CIs da `developer` (execuções e SHAs no CSV); registro de defeitos.

**Leitura.**
- **A Sprint 4 concentrou os defeitos (1,40 por issue),** na semana do PC1, quando dados, ML, banco e painel foram
  integrados pela primeira vez. Cinco dos sete foram pegos **na revisão**, antes de chegar à `developer`: a revisão
  por PR funcionou como barreira. Depois do PC1, os defeitos caíram para 0,50 e 0 por issue.
- **A cobertura ficou acima de 90% em todas as Sprints,** caindo devagar (96% → 92%) enquanto o código cresceu de
  472 para 4.096 linhas, quase 9 vezes. A queda é pequena para esse crescimento e fica dentro da meta proposta (pelo
  menos 90%, sem cair mais de 2 pontos entre Sprints).
- **Limite da medida:** um defeito corrigido dentro do mesmo PR que o criou não aparece, e a cobertura mede linhas
  exercitadas, não a qualidade dos testes.

### Débito técnico: retrato de 29/11/2026

Sem rótulo de débito técnico no histórico, não há série por Sprint (N/D nas Sprints 1 a 6). Este é o primeiro
retrato. Daqui em diante, ele é refeito no fechamento de cada Sprint, e a regra da Q3.5 vale a partir dele: o número
não pode crescer por duas Sprints seguidas.

**Quadro 3 — Débito técnico conhecido em 29/11/2026**

| Item | Origem | Situação |
|---|---|---|
| Proteger as branches `developer`, `main` e `docs` | #110, R-01 | Aberto |
| Tirar `Datasets/tweetsent.csv` da árvore | #110, R-02 | Aberto |
| Unificar a política de commits e branches | #110, R-03 | Aberto |
| Criar tags por Sprint | #110, R-04 | Aberto |
| Corrigir o catálogo de itens de configuração | #110, R-05 | Aberto |
| Registrar as exceções | #110, R-06 | Aberto |
| Corrigir os links da documentação | #110, R-07 | Aberto |
| PRs integrados sem revisão formal (#81, #115, #116 e #126) | Aceites da PO | Registrado; o #126 repete código já aprovado no #124 e no #125 |
| "Assunto congelado": com 50 textos, a busca do Usuário não chama mais o X | D-19 | Limitação conhecida; trabalho futuro |
| Inferência na GPU só com NVIDIA (CUDA) | Teste do Ricardo, 28/11 | Limitação registrada |

Fonte: issues #110 e #86, aceites da PO e notas de 28/11/2026.

**Total: 10 itens**, dos quais 7 são da gerência de configuração (#110). Pagar os itens R-01 a R-07 reduz o débito
para 3, todos limitações de produto já documentadas.



| ID / objetivo | Dado e origem verificável | Interpretação | Ação / responsável proposto |
|---|---|---|---|
| R01 / G3 | [CI 43503741871](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/actions/runs/43503741871), SHA B, 13/11/2026 20:40:37 UTC; [job 132155891920](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/actions/runs/43503741871/job/132155891920): **814 coletados/aprovados, 0 falhas, 0 skips, 10 warnings, 21,40 s; cobertura de linhas src: 93%** (2699 statements, 176 missing) | Log do job consultado diretamente. Banco mongo:7 inicializado; testes de banco reais executam no CI. BERTweet e HTTP externo são simulados na suíte. Cobertura não mede acurácia do modelo. | QA mantém referência imutável e separa reteste local, descrito no [relatório](../qa/inspecao/RELATORIO_EXECUCAO.md). Não trocar esse resultado por contagem declarada no PR #81. |
| R02 / G3 | [`docs/qa/pc1/STATUS_FINAL.md`](../qa/pc1/STATUS_FINAL.md): 538 aprovados / 94%, referência histórica de 09/11, combinação documentada de PRs | Resultado histórico, sem atribuição ao SHA B. | Preservar arquivo original; usar o relatório atual na inspeção. |
| R03 / G3 | [PR #83](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/pull/83), head `7009500027fe1acfbe6dad997ef79730453c29b3`: **OPEN, não integrado**; descrição informa 707 aprovados, 8 skips, 94%, base `fe83ad0` | Walkthrough em revisão, com corte anterior. Seus números não são execução local atual. | Revisores devem reconciliar com a base B antes de integrar. |
| R04 / G1 | [`docs/experimentos_bpsad.md`](../experimentos_bpsad.md) em B preserva acurácia baseline 70,10% e BERTweet 67,70%; F1 macro 59,65% / 55,43%, declarados no contexto do PR #64 | O próprio documento diz que a auditoria não os reproduziu. Não provam atendimento de RNF01. | Prosseguir com reprodução independente pela #85, sem alterar meta. |
| R05 / G1 | [PR #89](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/pull/89), head `4a0e338c2a4f919b7095c3821339228b9a7c620b`: **OPEN, não integrado**. JSONs identificados abaixo contêm amostra 10.000, treino 8.000, teste 2.000, seed 42; distribuição do teste POS=1371, NEG=319, NEU=310 | Artefatos do autor disponíveis para revisão; consistência aritmética conferida nesta inspeção, sem reexecutar amostragem/inferência. Seed consta do JSON de amostragem, não é deduzida do CSV. | Ricardo/Gabriel fornecem ambiente e dados autorizados; Renato reproduz. PO avalia recomendação após revisão. |
| R06 / G1 | Mesmo JSON #89: baseline acc=0,701, F1macro=0,5964593556860648; BERTweet acc=0,677, F1macro=0,5543063931312299 | Matrizes totalizam 2.000 e reproduzem esses valores por aritmética. Diferença BERTweet−baseline: **−2,40 pp** de acurácia e **−4,2153 pp** de F1 macro; arredondamento a 4 casas, sem intervalo de confiança disponível. | Investigar classe neutra e domínio; não concluir superioridade geral de um modelo nem revisar ~80% automaticamente. |
| R07 / G1 | JSON #89: baseline 0,6395417 s e RSS 0,19216156; BERTweet 148,5326237 s e RSS 1,07770538, campo denominado `memoria_rss_gb_apos_execucao` | Declaração do autor. Fórmula do script divide por 1024³ (GiB). Tempos incluem treino/carregamento; RSS é posterior, não pico; comparação não controlada. | Instrumentar aquecimento, repetições, hardware e pico antes de decidir orçamento de desempenho. |
| R08 / G1 | [#85](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/85), [#86](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/86), ambas abertas na consulta: meta original ~80%, reprodução e revisão documental pendentes | BPSAD mede avaliações de produtos, com nota convertida em sentimento; não é o mesmo domínio de tweets. Independência do pré-treinamento não comprovada. | ML/QA recomendam com limitações; PO ratifica eventual nova meta. Aceite formal não localizado nestas fontes. |
| R09 / G2 | `gh project list --owner FGA0138-MDS-Ajax --format json`: recusado por token sem escopo **read:project**, em 14/11/2026 | Projects não inspecionável com a credencial disponível; não significa que não existam estimativas no board. | Responsável de gestão exporta campos/histórico com autorização. Nenhuma alteração de escopo do token feita nesta tarefa. |
| R10 / G2 | Issues [#4](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/4), [#17](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/17), [#22](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/22), [#26](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/26), [#32](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/32) solicitam SP a estimar, sem números nos corpos consultados | **Superado pela D-14 (24/11):** o progresso passou a ser contado por issues concluídas, ver a análise por Sprint acima. Registro histórico de 14/11: **SP, velocidade por Sprint, média de velocidades e burndown histórico: N/D.** Ausência de Planning estimado e snapshots diários verificáveis nas fontes acessadas. Número de issues/PRs não substitui SP. | Estimar no próximo Planning; coletar snapshots prospectivamente. Não reconstruir série com datas de merges. |
| R11 / G3 | [PR #81](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/pull/81) integrado em B; sua descrição declara 750 aprovados/8 pulados e também pede não mesclar antes de resolver aceite/custo | Código integrado não equivale a homologação. Divergência de governança documentada, sem presumir autorização ou reverter integração. | PO/equipe resolvem custo, relevância e aceite; gestão registra decisão. Nenhum XFetch real acionado nesta inspeção. |

## Confronto com a Visão histórica e comentários do professor

Fonte: Visão v1.0.0, 30/09/2026, seção 5.1, pp. 28–32; versão original e
anotada identificadas no [relatório](../qa/inspecao/RELATORIO_EXECUCAO.md#fonte-histórica-recuperada).
Nenhum resultado ausente foi preenchido com números das metas.

| Registro | Dado documental e interpretação | Decisão / ação |
|---|---|---|
| R12 / gestão | Métrica 1.1 exige cálculo diário, mas prevê atualização semanal; 1.2 usa Sprint 2 como base e variação máxima de 20%. Sem SP/snapshots acessíveis: resultados N/D | Propor captura diária/análise semanal; base e variação atuais N/D, sem reconstituição da Sprint 2. Equipe deve fundamentar limites antes de ratificação. |
| R13 / qualidade | Métrica 2.2 fala em tamanho de código e divide por US concluídas; 2.3 conta issues rotuladas como débito técnico. Não há cadastro completo de defeitos por Sprint, aceite de US nem snapshots de rótulos nas fontes verificadas | Densidade e evolução de débito: N/D. Os quatro casos deste dossiê não são censo de defeitos e não podem fornecer o numerador de todas as Sprints. |
| R14 / cobertura | O2/Q4 histórico não tinha métrica correspondente; anotação do professor solicita esse vínculo. Coleta atual R01/E2 fornece 93% CI / 92% local em src, com limites distintos | Usar G3/Q3.2 do plano; não definir limiar novo de aceite por inferência. |
| R15 / usabilidade | Métrica 3.1 estabelece 85% global e 70% por tarefa; O3/Q2 de concordância não tinha medida. Comentário do professor pede completar a correspondência e justificar referências | **Métrica 3.1 executada em 29/11/2026 (Issue #63), com registro retrospectivo feito no mesmo dia, depois das sessões (3 participantes, sem medição de tempo):** **100% (15/15 tarefas concluídas por 3 participantes externos sem ajuda)** e **100% (3/3)** em cada uma das 5 tarefas — metas global (≥ 85%) e por tarefa (≥ 70%) atingidas; ver [registro do teste de usabilidade](../qa/TESTE_USABILIDADE_M3_1.md). Concordância (O3/Q2) permanece N/D, sujeita à ratificação de PO/QA. |
| R16 / testes | Visão seção 6.2: T01=coleta, T02=importação, T08=RF07/classificação, T18=RNF02/responsividade. Backlog p. 27 escreve RF02 para responsividade | Matriz segue roteiro histórico e registra conflito RF02/RNF02 para PO, sem editar PDFs. T11–T13 continuam testes de sistema com critérios pela UI; aprovação de API é parcial. |

## Auditoria aritmética dos artefatos do PR #89

Fontes imutáveis consultadas, fora de B:

- [Avaliação JSON](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/4a0e338c2a4f919b7095c3821339228b9a7c620b/docs/resultados_bpsad/avaliacao_pc1_final.json), blob `d48514dba91be362a227f962ef4cf18910692749`.
- [Amostragem JSON](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/4a0e338c2a4f919b7095c3821339228b9a7c620b/docs/resultados_bpsad/relatorio_amostragem_pc1.json), blob `2340c315079be4ba535ea06d32134303df29e72b`.

Hash da amostra **declarado** no JSON de avaliação:
`607fd459fdf7cb1721d154dce7322d9256d9dcd9d4cc712ccc589907eeb659b6`.
CSV/corpus completo não acessados nesta inspeção; hash não recalculado.
Versões declaradas: Python 3.12.10, pandas 3.1.1, scikit-learn 1.9.1,
pysentimiento 0.7.3, torch 2.15.0+cpu e psutil 7.2.2. Revisão exata dos pesos,
hardware e IC: N/D nestes JSONs. O nome do checkpoint não fixa a revisão.

Matrizes (linhas reais, colunas previstas, ordem positivo/negativo/neutro):

| Modelo | Linha positivo | Linha negativo | Linha neutro | Diagonal / N |
|---|---|---|---|---|
| Baseline | 1065, 101, 205 | 56, 209, 54 | 123, 59, 128 | 1402 / 2000 |
| BERTweet | 1031, 136, 204 | 33, 249, 37 | 146, 90, 74 | 1354 / 2000 |

Valores por classe publicados no JSON (arredondados aqui a seis casas):

| Modelo / classe | Precisão | Recall | F1 | Suporte |
|---|---:|---:|---:|---:|
| Baseline / positivo | 0,856109 | 0,776805 | 0,814532 | 1371 |
| Baseline / negativo | 0,566396 | 0,655172 | 0,607558 | 319 |
| Baseline / neutro | 0,330749 | 0,412903 | 0,367288 | 310 |
| BERTweet / positivo | 0,852066 | 0,752006 | 0,798915 | 1371 |
| BERTweet / negativo | 0,524211 | 0,780564 | 0,627204 | 319 |
| BERTweet / neutro | 0,234921 | 0,238710 | 0,236800 | 310 |

Conferência efetivamente executada com Python padrão, em 14/11: para cada matriz,
somar células, linhas e diagonal e calcular `F1c=2*Mcc/(soma_linha_c+soma_coluna_c)`;
a média dos três F1 coincide com o JSON. A reexecução completa de ML é **NÃO
EXECUTADA**. Essa conferência não verifica origem das previsões nem independência.
O suporte positivo de 1371/2000 mostra desbalanceamento; F1 neutro do BERTweet é
0,2368. Comparar somente acurácia ocultaria esse resultado.

## Coleta prospectiva e revisão

| Momento | Registro mínimo a iniciar | Uso na análise |
|---|---|---|
| Próximo Planning | ID da Sprint, datas/dias úteis, baseline de escopo e SP estimados pela equipe; definição de item aceito e tratamento de carry-over | Fixar denominadores sem estimar retrospectivamente. |
| Cada Daily | Snapshot com data/fuso, itens restantes, SP, bloqueios e mudanças de escopo com decisão | Produzir burndown apenas a partir do primeiro snapshot verificável. |
| Review | Evidência de aceite por item e data, itens carregados e causas; SP aceitos | Calcular velocidade da Sprint válida; não creditar o mesmo item duas vezes. |
| Retrospectiva | Questão GQM, dado, interpretação, decisão, responsável e próxima revisão | Avaliar utilidade da coleta e corrigir processo. |
| Avaliação ML | SHA, hashes, amostragem, versões/revisões, domínio, matriz, suporte, comandos, log e parecer de reprodução | Comparar modelos/meta com limites explícitos. |

Responsáveis propostos: SM mantém registros de gestão; equipe estima; PO registra
aceite; Ricardo/Gabriel executam avaliação; QA audita. Confirmação desses papéis e
acesso a Projects permanecem pendentes. Não se atribui velocidade zero nem se
calcula média de uma lista vazia.

## Regularização da Mini-tarefa GQM

Revisão documental sobre developer `c47ceaba7aee4f1f15318e29821f4b30bb6ab147`,
após #91, em 14/11/2026. Não representa nova execução ML. As linhas R01–R16
mantêm seus cortes históricos. À época da nova consulta, #90 (Draft, head `6aa6a38`),
#92 (head `25f2587`) e #89 (head `4a0e338`) estavam abertos e apenas #91 integrado;
subsequentemente, #90, #92 e este ajuste (#94) foram integrados à `developer`,
permanecendo #89 em aberto.
As fontes, hashes, páginas e links fixados estão no
[plano atualizado](PLANO_GQM_VIGENTE.md#regularização-posterior-ao-pr-91-fontes-e-estado).

| Registro | Evidência / resultado | Análise e ação |
|---|---|---|
| R17 / M2 e alerta por classe | Mini-tarefa §2.4, p. 9: F1 de qualquer classe <60%; §2.2, p. 7: M2 macro | Corrige a indicação anterior de limiar por classe N/D. O limiar histórico existe; ratificação de critério/aceite permanece pendente (PO-02/PO-12). |
| R18 / M3 | §2.2, p. 7: diferença entre treinamentos consecutivos em pp; §2.3, p. 8: frequência a cada treino e marcos S3/S7 | Estado N/D: não há duas avaliações temporais comparáveis demonstradas. Diferença entre modelos BPSAD não é evolução temporal. Adaptação ao checkpoint em avaliações candidatas é proposta PO-01b/PO-12. |
| R19 / faixas | §2.4: ≥80% e >90% se sobrepõem; 70–79% deixa fronteira decimal ambígua | Plano propõe [0,70), [70,80), [80,90], (90,100], sem arredondamento prévio; prioridade de auditoria e mudança do aceite automático dependem PO-02/PO-12. |
| R20 / execução | Código em c47ceab mantém inferência de checkpoint, treino somente do baseline comparativo e testes com substitutos | Nenhuma evidência nova de fine-tuning, treinamento próprio BERTweet ou reprodução independente nesta tarefa. RF03–RF07/T04–T08 a ratificar em PO-01a/b; RNF01 em PO-02; aceite por SHA em PO-13. |

Comparação do corte individual de 60% aos JSONs do #89, sem arredondamento
para decidir (valores exibidos em % com quatro casas):

| Modelo | F1 positivo | F1 negativo | F1 neutro | Alerta histórico por classe |
|---|---:|---:|---:|---|
| Baseline | 81,4532% | 60,7558% | 36,7288% | Neutro abaixo de 60% |
| BERTweet | 79,8915% | 62,7204% | 23,6800% | Neutro abaixo de 60% |

Ambos não satisfazem a referência de ausência de classe abaixo de 60% nos
resultados declarados. Positivo/negativo ultrapassam o corte, sem implicar aceite.
F1 macro de 59,6459%/55,4306% é outra medida e não determina qual classe falhou.
Acurácia baseline 70,10% corresponde à categoria proposta Atenção; BERTweet
67,70% à categoria proposta Crítico; nenhum alcança a meta original ~80%.
Essas categorias são análise documental proposta, não decisão de replanejamento
ou reprovação/aprovação formal da PO.

Limitações: teste BPSAD de 2.000 registros, suporte 1371/319/310, avaliações de
produtos e notas convertidas em sentimento; não extrapolar para tweets. Amostra
10.000, seed 42, treino baseline 8.000; pesos BERTweet pré-treinados não foram
ajustados nesses 8.000 por evidência disponível. Hash do CSV é declarado no
JSON, sem corpus local para recalcular. Independência do pré-treinamento não
comprovada; ausência de repetição independente e intervalos de incerteza impede
atribuir homologação. Métricas/limiares e domínio de aceite dependem PO-02/PO-12.

Validação desta regularização: links Markdown e âncoras locais dos dois arquivos
conferidos por Python; matrizes recalculadas para F1 individual, regra estrita
<60% (inclusive fronteira 60%), sinais/unidade de M3 e partição das categorias
conferidos. Foram verificados 100.001 valores de acurácia em [0,100], mais
fronteiras 70/79/80/90 e entradas inválidas: cada valor válido pertence a uma
única categoria. Esses são testes aritméticos/documentais, não novas medições ML.
`uv lock --check` e `make lint` concluíram com saída 0, usando o ambiente isolado
`/tmp/sentia-sol-medium-venv`; `git diff --check` aprovado. Sem alteração de
produção/testes e sem reexecução ML local; o resultado do CI do novo PR deve ser
consultado por seu HEAD, sem reutilizar contagens de R01 como execução nova.

## Ajuste após revisão independente do PR #94

A revisão comunicada pelo usuário classificou o PR como apto com ressalvas,
sem bloqueantes. Este ajuste registra somente os dois pontos solicitados:

| Registro | Correção e fonte | Estado / limite |
|---|---|---|
| R21 / O1 → G2/Q2.1 | Mini-tarefa §§3.3–3.4, pp. 11–13, e D28 do #90: `δs=100*(Vs-μs)/μs`, com μs calculada somente sobre Sprints anteriores válidas; duas Sprints consecutivas com δs < −20% acionam historicamente replanejamento | Média zero/indisponível, SP ou aceite ausentes: N/D; se faltar uma variação, gatilho não verificável. Sem novas estimativas, séries ou decisão da PO; ratificação PO-12/PO-13 permanece pendente. |
| R22 / O2 → G1/Q1.7 | Identificador próprio Q1.7 para M3, com link à definição existente em pontos percentuais e condições temporais; Q1.5 preservada como diferença BERTweet/baseline | M3 continua N/D. O1→G2, O2→G1/G3 e O3→G4 preservados, sem renumerar objetivos históricos. |

Validação documental deste ajuste: links/âncoras locais e unicidade dos
identificadores conferidos; fórmula usa a média anterior no denominador, com
checagens aritméticas de sinal, zero/ausência e fronteira estrita −20% para duas
Sprints consecutivas. Valores usados nessas checagens são sintéticos, não dados
do projeto. `git diff --check`, `uv lock --check` e `make lint` aprovados; nenhum
código de produção, teste ou arquivo fora destes dois Markdown foi alterado.
