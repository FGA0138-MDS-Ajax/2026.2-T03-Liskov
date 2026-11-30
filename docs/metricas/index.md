# Métricas

As métricas seguem o modelo **GQM** (Goal, Question, Metric) do [plano GQM vigente](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/metricas/PLANO_GQM_VIGENTE.md). O progresso é contado por **issues concluídas por Sprint** (decisão D-14, de 24/11/2026).

!!! note "Data dos números"
    Retrato do GitHub de **30/11/2026**, depois do fechamento do marco da Sprint 7 (tag `sprint-7`). A fonte completa, com a análise de cada Sprint, é o [Registro e análise de métricas](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/metricas/REGISTRO_E_ANALISE.md).

<div class="sentia-kpis" markdown>
<div class="sentia-kpi"><strong>47</strong><span>issues concluídas nas Sprints 1 a 7</span></div>
<div class="sentia-kpi positivo"><strong>92%</strong><span>cobertura de testes em <code>src</code> (Sprint 7)</span></div>
<div class="sentia-kpi"><strong>1.024</strong><span>testes aprovados na CI (Sprint 7)</span></div>
<div class="sentia-kpi positivo"><strong>100%</strong><span>tarefas concluídas no teste de usabilidade</span></div>
</div>

## Entrega por Sprint

![Issues comprometidas, concluídas e carry-over por Sprint](graficos/issues_por_sprint.svg){ .sentia-grafico loading=lazy }

| Sprint | Comprometidas | Concluídas | Cumprimento | Faixa | Pontualidade | Carry-over |
|---|---:|---:|---:|---|---:|---|
| 1 | 4 | 4 | 100% | adequada | 100% | — |
| 2 | 10 | 10 | 100% | adequada | 0% | — |
| 3 | 2 | 2 | 100% | adequada | 0% | — |
| 4 | 5 | 5 | 100% | adequada | 0% | — |
| 5 | 7 | 6 | 85,7% | atenção | 100% | #26 |
| 6 | 12 (1 antecipada) | 7 | 63,6% | desvio | 42,9% | #26, #30, #31, #32 |
| 7 | 13 | 13 | 100% | adequada | 100% | — |

**Leitura.** O ponto fraco do projeto foi o prazo, não o volume entregue. Nas Sprints 2 a 4 todas as issues fecharam depois do prazo do milestone, por isso a pontualidade é medida à parte. A partir da Sprint 5, o atraso aparece como carry-over explícito. Na Sprint 7, as 13 issues fecharam no prazo, incluindo as 4 que vieram da Sprint 6; por isso a variação sobre a média foi de +129,4%, sem indicar ganho de produtividade. Nenhuma Sprint ficou abaixo de −20% da média, então o gatilho de replanejamento por queda de entrega não disparou.

## Burndown

=== "Sprint 7"

    ![Burndown da Sprint 7](graficos/burndown_sprint7.svg){ .sentia-grafico loading=lazy }

    O escopo cresceu de 11 para 13 issues em 26/11, com a entrada da #113 e da #120. As 13 fecharam até 30/11.

=== "Sprint 6"

    ![Burndown da Sprint 6](graficos/burndown_sprint6.svg){ .sentia-grafico loading=lazy }

=== "Sprint 5"

    ![Burndown da Sprint 5](graficos/burndown_sprint5.svg){ .sentia-grafico loading=lazy }

## Qualidade: defeitos e cobertura

Um **defeito** é um PR de correção integrado (PR do tipo `docs` que só corrige texto não conta) ou um item do [registro de defeitos](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/qa/inspecao/DEFEITOS_E_CORRECOES.md). A **cobertura** é a da última CI verde da `developer` até o fim do prazo da Sprint.

| Sprint | Defeitos | Pegos na revisão | Após a integração | Defeitos por issue | Cobertura de `src` | Linhas de `src` | Testes aprovados |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 a 3 | 2 | 0 | 2 | 0,12 | 96% | 472 | 145 |
| 4 | 7 | 5 | 2 | 1,40 | 94% | 1.601 | 538 |
| 5 | 3 | 1 | 2 | 0,50 | 93% | 3.176 | 837 |
| 6 | 0 | 0 | 0 | 0,00 | 93% | 3.434 | 913 |
| 7 | 1 | 0 | 1 | 0,08 | 92% | 4.096 | 1.024 |

**Leitura.** A Sprint 4, semana do primeiro ponto de controle, concentrou os defeitos: foi quando dados, ML, banco e painel foram integrados pela primeira vez. Cinco dos sete foram pegos na revisão de PR, antes de chegar à `developer`. A cobertura ficou acima de 90% em todas as Sprints, mesmo com o código crescendo quase 9 vezes.

## Usabilidade

O teste de usabilidade da métrica 3.1 foi feito em 29/11/2026 ([issue #63](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/63)) com 3 participantes externos: **15 de 15 tarefas concluídas sem ajuda (100%)**, e 100% em cada uma das 5 tarefas. As metas eram ≥ 85% no geral e ≥ 70% por tarefa. Limitações: amostra mínima (3 participantes), registro feito depois das sessões, no mesmo dia (registro retrospectivo), e sem medição de tempo. Detalhes no [registro do teste](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/qa/TESTE_USABILIDADE_M3_1.md).

## Classificador (BPSAD)

Avaliação em 2.000 avaliações de produtos do BPSAD, declarada no PR #89:

| Modelo | Acurácia | F1 macro | F1 positivo | F1 negativo | F1 neutro |
|---|---:|---:|---:|---:|---:|
| Baseline TF-IDF + Regressão Logística | 70,10% | 59,65% | 81,45% | 60,76% | 36,73% |
| BERTweet (PySentimiento) | 67,70% | 55,43% | 79,89% | 62,72% | 23,68% |

!!! warning "Limites"
    O BPSAD é de avaliações de produtos, não de tweets, e a classe neutra tem pouco suporte (310 de 2.000). Nenhum dos modelos atinge a meta de 80% do RNF01. A API usa o BERTweet original (67,70%); o melhor resultado experimental foi 77,80%, com o modelo ajustado, que não foi adotado porque piorou no TweetSentBR (D-03). O resultado está registrado como limitação no Documento de Visão.

## Fontes

- [Mini-tarefa GQM v3.0 (PDF)](../documentos/gqm-v3.0.pdf)
- [Plano GQM vigente](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/metricas/PLANO_GQM_VIGENTE.md)
- [Registro e análise de métricas](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/metricas/REGISTRO_E_ANALISE.md)
- Dados brutos: [`velocidade_equipe.csv`](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/metricas/velocidade_equipe.csv) e [`qualidade_por_sprint.csv`](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/metricas/qualidade_por_sprint.csv)
- [Plano de testes](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/qa/inspecao/PLANO_TESTES_ATUAL.md) e [relatório de execução](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/qa/inspecao/RELATORIO_EXECUCAO.md)
