# Plano GQM para acompanhamento vigente

> **Versão de 29/11/2026 (#111, M-05).** Esta versão incorpora as considerações do professor na Mini-tarefa GQM
> (nota 9,1; ver [Considerações do professor e atendimento](#considerações-do-professor-e-atendimento)) e a
> decisão **D-14**: o progresso é medido por **issues concluídas por Sprint, sem estimativa por pontos**. As
> medições de projeto estão em [`velocidade_equipe.csv`](velocidade_equipe.csv) e em [`graficos/`](graficos/),
> geradas por [`scripts/metricas_sprints.py`](../../scripts/metricas_sprints.py).
>
> Defeitos, cobertura e débito técnico por Sprint (M-02) estão em [`qualidade_por_sprint.csv`](qualidade_por_sprint.csv)
> e na seção "Qualidade por Sprint" do [registro](REGISTRO_E_ANALISE.md#qualidade-por-sprint-m-02).
>
> **Mini-tarefa GQM revisada (M-06):** versionada em
> [`fontes/mini-tarefa-gqm-revisada.pdf`](fontes/mini-tarefa-gqm-revisada.pdf), na versão entregue, sem os
> comentários do professor (SHA-256 `8cdc2ad281fb3f62c30c28b0d8c582fb76125ad58ba3d8faa14af1f480056566`).
>
> **Aceite da PO:** pendente; a PO registra o aceite no PR que integra esta versão (#111).

## Considerações do professor e atendimento

A Mini-tarefa GQM revisada recebeu nota 9,1 (objetivo 2,0/2,0; fundamentação 1,3/1,5; coleta 2,4/2,5; análise
2,7/3,0; ABNT 0,7/1,0). O quadro abaixo liga cada ponto cobrado à seção que o resolve.

**Quadro 1 — Considerações do professor e onde foram atendidas**

| Critério | O que foi cobrado | Atendimento neste plano |
|---|---|---|
| Fundamentação | Origem e justificativa do limite de F1 abaixo de 0,60 | [Origem e justificativa dos limites](#origem-e-justificativa-dos-limites) |
| Fundamentação | Origem e justificativa da variação de ±20% | [Origem e justificativa dos limites](#origem-e-justificativa-dos-limites) e Q2.1 |
| Coleta | Procedimento para divergências na atribuição dos rótulos de referência | [Validação dos dados de avaliação](#validação-dos-dados-de-avaliação), item 1 |
| Coleta | Classe sem previsões (divisão por zero na precisão ou no F1) | [Validação dos dados de avaliação](#validação-dos-dados-de-avaliação), item 2, e Q1.2 |
| Análise | Número mínimo de Sprints válidas antes de usar a média com ±20% | Q2.1: no mínimo **3 Sprints anteriores encerradas** |
| Análise | Cumprimento abaixo de 100% não distingue 95% de 40% | Q2.3: **quatro faixas de cumprimento**, com a ação proporcional ao desvio |
| ABNT | Quadros sem número, título e fonte | Quadros numerados, com título e "Fonte:" |

Fonte: avaliação do professor na Mini-tarefa GQM revisada (2026); elaboração da equipe.

Referência da inspeção: **14/11/2026**. Código observado: `developer` em
`1723a7d62d55fa98fbf6eaf5cc9da80650dbe920` (base B). Este plano operacionaliza a
coleta futura e identifica a evidência disponível; não registra aceite da PO nem
substitui o GQM acadêmico original. A meta original **aproximadamente 80% de
acurácia** permanece, conforme [#85](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/85)
e [#86](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/86).

A Visão v1.0.0 (30/09/2026), seção 5.1, pp. 28–32, foi recuperada do arquivo
local `Correções Doc_Visao.zip`, junto da versão anotada pelo professor. Os
hashes e a identificação estão no [relatório](../qa/inspecao/RELATORIO_EXECUCAO.md#fonte-histórica-recuperada).
A Mini-tarefa GQM separada foi recuperada nesta regularização; suas definições
e a identificação dos três PDFs constam na seção seguinte. O pacote de
pré-inspeção permanece não localizado. As metas originais são preservadas até
revisão formal.


## Regularização posterior ao PR #91: fontes e estado

Base desta alteração: `c47ceaba7aee4f1f15318e29821f4b30bb6ab147`, após
[merge do #91](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/pull/91).
Os registros originais da inspeção em B continuam históricos, não novas medições.
Na consulta inicial de 14/11/2026 (#89, #90 em Draft e #92 então abertos), foram
consultados os documentos acadêmicos do
[#90 (`MATRIZ_DIVERGENCIAS.md`, originalmente SHA `6aa6a38`)](../revisao-academica/MATRIZ_DIVERGENCIAS.md)
(D26–D29) e o catálogo do
[#92 (`PLANO_REGULARIZACAO.md`, originalmente SHA `25f2587`)](../inspecao/PLANO_REGULARIZACAO.md).
Posteriormente, #90, #91, #92 e esta regularização (#94) foram integrados à
`developer`; permanecem abertos #83 e #89 (contra `developer`) e #93 (contra
`docs`), mantendo-se as propostas sem inferir aprovação automática da PO.

Fontes locais lidas por extração textual em 14/11 (registro histórico; desde 29/11, a Mini-tarefa revisada está versionada em `fontes/`, por decisão da PO):

| Fonte | Identificação SHA-256 | Trecho usado |
|---|---|---|
| Mini-tarefa, `T03_Liskov - Tarefa GQM.pdf`, 14 páginas | `ecb629621eb253d4b85f78aa17f42db1012b4498369268681595782fc6cda0d4` | §§2.2–2.4, pp. 7–9: Q1/M1 acurácia, Q2/M2 macro, Q3/M3 temporal e regra por classe; §§3.2–3.4, pp. 10–13: velocidade/burndown |
| Visão original v1.0.0, 41 páginas | `9da7c31fa07a012bfa68e541dcbdc18453075256377737253a7a3b84506c7ccd` | §5.1, pp. 28–32 e T04–T08, pp. 36–37 |
| Arquitetura original v1.0.0, 29 páginas | `8596fbb6e102da2d71919e0ccb75fffa9f7e94802280b49e66f2284958becd19` | Classificador/vetorizador treinados e .pkl, confrontados com o código atual |

### Origem e justificativa dos limites

Os dois limites cobrados pelo professor vêm de decisões da própria equipe, registradas antes desta revisão. Não
há referência bibliográfica que fixe esses valores; por isso, cada um traz a justificativa da escolha.

- **F1 de uma classe abaixo de 0,60** (Mini-tarefa, §2.4, p. 9). Com três classes, um F1 de 0,60 corresponde,
  por exemplo, a precisão e revocação de 0,60: a classe é confundida em cerca de 4 de cada 10 casos. Abaixo
  disso, a média geral (acurácia) pode parecer aceitável enquanto uma classe inteira fica pouco confiável, que é o
  risco que a fundamentação da Mini-tarefa (§2.1) descreve para dados desbalanceados. O limite é um **alerta de
  investigação**, não um critério de aceite. Resultado registrado: a classe neutra ficou em 23,68% (BERTweet
  original) e 36,73% (baseline) no BPSAD, abaixo do alerta, e por isso foi feita a análise de erros
  ([M-04](analise_erros_bertweet_M04.md)).
- **Variação de ±20% nas issues concluídas** (Visão v1.0.0, §2.6, gatilho de replanejamento). Com 4 a 13 issues
  por Sprint, 20% equivale a 1 a 3 issues: é a menor variação que muda o que cabe na Sprint seguinte. Variações
  menores são ruído de uma issue que fechou um dia antes ou depois. O limite só vale com a média de **pelo menos
  3 Sprints anteriores encerradas** (Q2.1), para não comparar com uma média de uma ou duas Sprints.

### Validação dos dados de avaliação

1. **Divergência nos rótulos de referência.** Antes de cada nova avaliação, duas pessoas da equipe rotulam,
   cada uma sem ver a outra, uma amostra aleatória de 100 textos do conjunto de teste (ou todos, se forem menos
   de 100), com a mesma instrução. Registra-se a concordância (`concordantes / 100`). Os textos discordantes
   vão para uma terceira pessoa, que decide; a decisão e o motivo ficam no registro. Se a concordância entre as
   duas pessoas e o rótulo do conjunto ficar **abaixo de 70%**, o conjunto não é usado para decidir aceite sem
   antes revisar a instrução ou os rótulos. Nos conjuntos públicos já usados (BPSAD, com sentimento derivado da
   nota do produto, e TweetSentBR), os rótulos não foram refeitos pela equipe; isso é registrado como limitação
   de cada resultado.
2. **Classe sem previsões ou sem exemplos (divisão por zero).** As regras são fixas, para os resultados serem
   comparáveis:
   - classe **sem exemplos no teste** (`TP + FN = 0`): revocação e F1 ficam **N/D**, a classe sai do F1 macro e
     o relatório diz isso; a avaliação não decide sobre o equilíbrio entre as classes;
   - classe **com exemplos, mas sem nenhuma previsão** (`TP + FP = 0`): precisão **N/D**, revocação 0 e
     **F1 = 0**. Isso dispara o alerta de F1 abaixo de 0,60, porque o modelo nunca escolhe aquela classe;
   - o código usa `zero_division=0`; o relatório deve marcar à parte os valores que são N/D por estas regras,
     para o zero da biblioteca não ser lido como medição.

### F1 individual: regra histórica e condições

A Mini-tarefa §2.2 define M2 como **F1 macro**, mas §2.4, p. 9, acrescenta uma
regra diferente: **F1 de qualquer classe abaixo de 60% indica desequilíbrio**.
Portanto, monitorar `F1c=2*TPc/(2*TPc+FPc+FNc)` para cada classe; equivale a
`2*Pc*Rc/(Pc+Rc)` quando os denominadores são definidos. O corte é 0,60 na
escala [0,1] ou 60 na escala percentual. Exatamente 60% não dispara a regra
estrita <60%; superar o corte isoladamente não significa aceite de RNF01.

Exigir teste rotulado independente das escolhas de treino/hiperparâmetros,
classes/ordem/suporte explícitos e mesma amostra para comparar modelos. Sem suporte
real de uma classe, registrar avaliação insuficiente/N/D para decidir equilíbrio,
ainda que a biblioteca emita zero por `zero_division=0`. Publicar também F1 macro,
sem substituir os três valores individuais pela média. Coletar a cada avaliação
candidata; ML executa e QA revisa. O [registro](REGISTRO_E_ANALISE.md#regularização-da-mini-tarefa-gqm)
compara o limiar ao BPSAD: a classe neutra de ambos os modelos está abaixo do corte;
isso indica desequilíbrio nos resultados declarados, sem aprovação do modelo.

### M3: variação temporal da acurácia

Definição original (§2.2, p. 7): variação entre **treinamentos consecutivos**, em
**pontos percentuais**. Sua operacionalização é `M3(t)=A(t)-A(t-1)` quando A é
percentual, ou `100*(a(t)-a(t-1))` se a é proporção. A fonte não imprime equação
própria de M3; essa subtração explicita a unidade declarada, sem convertê-la em
variação relativa `100*(a(t)-a(t-1))/a(t-1)`.

Períodos originais: cada novo treinamento, com marcos de fim da Sprint 3 e
validação final na Sprint 7 (§2.3, p. 8). Para o checkpoint pré-treinado, propõe-se
medir entre avaliações/versões candidatas consecutivas comparáveis, com data e
Sprint registradas, sem chamar inferência de treinamento. Essa adaptação de Q3
para evolução de desempenho exige ratificação em PO-01b/PO-12.

Dados necessários: dois resultados ordenados do mesmo modelo/linhagem, SHA de
código, revisão de pesos/tokenizador, hash/versão e IDs do teste, N e suporte,
mesmo protocolo de rótulos, partição, amostragem e condições de inferência;
para baseline, seed e configuração de treino. Mudança de corpus/domínio exige
estrato ou nova série, sem atribuir diferença ao modelo. ML (Ricardo/Gabriel)
coleta; QA (Renato) revisa, conforme responsabilidade histórica proposta.

M3 positiva indica aumento de acurácia, negativa queda e zero estabilidade
numérica nas condições registradas; não demonstram significância estatística
nem causa por si. Mesmos pesos/teste/protocolo podem manter valor constante.
**Estado atual: N/D**, sem par temporal comparável demonstrado. Os −2,40 pp
BERTweet−baseline da mesma avaliação BPSAD são comparação entre modelos, não M3.
Não criar CSV ou gráfico temporal sem execuções reais; o CSV/notebook indicado
no PDF é destino planejado, não evidência de arquivo/execução existente.

### Faixas: preservação histórica e proposta sem sobreposição

§2.4, pp. 8–9, registra faixa esperada 75–90%, meta ~80%, faixas ≥80%,
70–79%, <70% e >90%. >90% também satisfaz ≥80%, e valores decimais entre 79
e 80 não têm fronteira explícita. Não arredondar antes da classificação.
A faixa esperada 75–90% é contexto histórico, não uma categoria adicional.

**Quadro 2 — Faixas de acurácia e encaminhamento**

| Acurácia A em %, antes de arredondar | Categoria proposta | Encaminhamento proposto |
|---|---|---|
| `0 <= A < 70` | Crítico | Investigar dados/erros e recomendar replanejamento à PO |
| `70 <= A < 80` | Atenção | Abrir melhoria e reavaliar; explicita o intervalo decimal 79–80 |
| `80 <= A <= 90` | Referência numérica de acurácia alcançada | Revisão de evidência, F1 por classe, domínio e PO antes de aceite |
| `90 < A <= 100` | Sob auditoria | Auditar duplicatas/vazamento/dificuldade antes de qualquer aceite |

Fonte: Mini-tarefa GQM, §2.4, pp. 8–9; elaboração da equipe.

Valores ausentes, não finitos, fora de [0,100] ou N=0: inválido/N/D, fora dessas
categorias. A condição F1c<60% é um **alerta independente** aplicável a qualquer
faixa; não sobrepõe as categorias de acurácia. Fronteiras, prioridade da auditoria
e substituição da aprovação automática escrita no histórico são **propostas
dependentes da PO (PO-02/PO-12)**, sem alterar unilateralmente critério de aceite.

### Modelo, requisitos e decisões

**Quadro 3 — Modelo, requisitos e decisões**

| Operação / vínculo | Evidência e interpretação vigente | Ratificação pendente |
|---|---|---|
| Inferência BERTweet / RF03–RF07, T04–T08 | `ClassificadorBertweet` carrega `pysentimiento/bertweet-pt-sentiment` via create_analyzer e chama predict; preserva texto, sem stopwords/stemming/TF-IDF externos. Revisão dos pesos ainda não fixada no carregador | PO-01a (RF03–RF06/T04–T07/ADR-001) e PO-01b (RF07/T08) |
| Avaliação do checkpoint / RNF01, US08, complemento de T08 | Comparar previsões com rótulos humanos calcula desempenho; isso não treina pesos. Testes com espião verificam contrato, não acurácia | PO-02 e reprodução independente #85/#89 |
| Treino baseline / comparador offline | TF-IDF + Regressão Logística ajustados somente na partição de treino; avaliar no teste congelado, sem ajustar hiperparâmetros por ele | PO-01b, papel separado do fluxo BERTweet |
| Fine-tuning BERTweet | **Atualizado em 29/11:** a equipe fez o ajuste fino na #103 (PR #109), com GPU (#102). O modelo ajustado chegou a 77,80% no PC1 do BPSAD, mas caiu de 83,90% para 64,87% no TweetSentBR; por isso o **modelo original continua na API** (D-03) | Decisão D-03 registrada na #86 |

Fonte: código em `src/processamento/classificacao/`, issues #85, #102 e #103 e decisões da PO (#86).

PO-12 abrange conciliação das questões/métricas/limiares e protocolo; PO-13
abrange aceite por requisito, cenário e SHA. Nenhum status numérico substitui
resposta datada da PO. O [plano de testes](../qa/inspecao/PLANO_TESTES_ATUAL.md)
e a [matriz](../qa/inspecao/MATRIZ_RASTREABILIDADE.md) permanecem referências do
#91; a pendência de localizar Mini-tarefa nesses documentos é histórica e está
superada por esta leitura, sem editar arquivos fora do escopo autorizado.

## Correspondência com o GQM histórico

A numeração G/Q deste plano é operacional e não renumera o histórico. Objetivo 1
histórico (projeto) corresponde a G2; Objetivo 2 (qualidade) a G1 e G3; Objetivo 3
(usabilidade/confiança) é complementado por G4 abaixo.

**Quadro 4 — Correspondência com o GQM histórico**

| Fonte histórica (Visão, seção 5.1) | Medida mantida / correspondência | Divergência e encaminhamento |
|---|---|---|
| O1/Q1 → 1.1 burndown, pp. 28–29 | G2/Q2.2; **issues abertas por dia** (D-14) | A unidade deixou de ser pontos: a equipe não estima por pontos. O burndown usa o horário de entrada de cada issue no milestone e o de fechamento, registrados pelo GitHub. |
| O1/Q2 → 1.2 velocidade, p. 29 | G2/Q2.1; **issues concluídas por Sprint** (D-14) | A variação de 20% é mantida, com a justificativa em [Origem e justificativa dos limites](#origem-e-justificativa-dos-limites) e o mínimo de 3 Sprints anteriores. |
| O2/Q1 → 2.1 desempenho, p. 30 | G1/Q1.1–Q1.7; acurácia ~80%, acrescida de medidas por classe e proveniência | Histórico fala em novo treinamento e notebooks; código usa checkpoint pré-treinado/scripts. Atualização proposta acompanha versão/amostra e #86, sem atribuir treinamento próprio inexistente. |
| O2/Q2 → 2.2 densidade de defeitos, pp. 30–31 | G3/Q3.4 abaixo | Definição diz tamanho do código, fórmula divide por histórias concluídas. Manter unidade defeitos/US, propor ajustar o nome/definição com PO, sem substituir por KLOC. |
| O2/Q3 → 2.3 débito técnico, p. 31 | G3/Q3.5 abaixo | Preservar contagem de issues rotuladas e regra histórica de não crescer por duas Sprints; faltam snapshots e política de rótulo. |
| O2/Q4 → cobertura, p. 30 | G3/Q3.2 | Questão sem métrica correspondente no histórico; anotação do professor, p. 28, pede completar a ligação. Medida de linhas proposta com escopo src explicitado. |
| O3/Q1 → 3.1 sucesso em tarefas, p. 32 | G4/Q4.1 abaixo | Preservar 85% no total e mínimo de 70% por tarefa como referências históricas a fundamentar, sem inventar sessões. |
| O3/Q2 → concordância dos usuários, p. 32 | G4/Q4.2 abaixo, nova medida proposta | Questão sem métrica histórica; anotação do professor, p. 28, pede ligação explícita. Não usar concordância como acurácia com verdade objetiva. |

Fonte: Visão v1.0.0, §5.1, pp. 28–32; elaboração da equipe.

## Objetivos, questões e medidas

**G1 — Qualidade do modelo:** analisar o classificador de sentimentos para avaliar
sua correção e limitações, sob a perspectiva de ML, QA e PO, em português e com
domínio, dados e versões explicitados. BERTweet pré-treinado é o caminho principal;
TF-IDF + regressão logística é um baseline comparativo separado.

Na tabela, M é a matriz de confusão: linha = classe real, coluna = prevista;
a ordem canônica é `positivo, negativo, neutro`, conforme
[`rotulos.py`](../../src/processamento/classificacao/rotulos.py).

**Quadro 5 — G1: questões e métricas da qualidade do modelo**

| Questão → métrica | Fórmula/unidade | Fonte e artefato exigido | Frequência e responsável proposto | Limite de interpretação → decisão esperada |
|---|---|---|---|---|
| Q1.1: acerta quantas classificações? → acurácia | `tr(M)/N`, `N=sum(M)`, proporção e % | [`avaliacao.py`](../../src/processamento/classificacao/avaliacao.py), JSON de avaliação, SHA do código e do CSV | Cada versão candidata, mudança de amostra/modelo; Ricardo/Gabriel executam, Renato audita (#85) | Se N=0: N/D e avaliação recusada. Comparar com ~80%; resultado abaixo exige análise e recomendação à PO, sem reduzir a meta unilateralmente. |
| Q1.2: trata as classes de forma equilibrada? → precisão, recall, F1 por classe e macro | `TPc=Mcc`; `FPc=sum_i(Mic)-TPc`; `FNc=sum_j(Mcj)-TPc`; `Pc=TPc/(TPc+FPc)`; `Rc=TPc/(TPc+FNc)`; `F1c=2TPc/(2TPc+FPc+FNc)`; `F1macro=sum(F1c)/3` | Mesmo JSON, suporte real por classe e relatório de `avaliar()`; campos estruturados por classe propostos no PR #89 | Mesma execução de Q1.1; ML + auditoria QA | Denominador zero: regras fixas em [Validação dos dados de avaliação](#validação-dos-dados-de-avaliação), item 2 (sem exemplos: N/D; sem previsões: F1 = 0 e alerta). N inteiro maior que zero é condição de entrada. Macro não é acurácia nem F1 ponderado. Limiar histórico: F1 de qualquer classe <0,60 aciona análise de desequilíbrio (Mini-tarefa §2.4, p. 9); não aplicar esse corte ao F1 macro. Ratificação de aceite pendente da PO. |
| Q1.3: quais erros são recorrentes? → matriz de confusão e suporte | `Mij=count(y=i, yhat=j)`; `suporte_i=sum_j Mij`; contagens inteiras | JSON com rótulos ordenados e matriz; conferência de somas contra N e distribuição do teste | Cada avaliação; ML, revisão QA | Não inverter eixos nem comparar matrizes com classes diferentes. Usar erros dominantes para selecionar análise qualitativa e novos cenários. |
| Q1.4: os dados e a execução são identificáveis? → tamanhos, hash, versões e separação | N de origem/descartados/duplicatas/conflitos/treino/teste por classe; `SHA256(bytes CSV)`; interseção de grupos normalizados treino/teste deve ser vazia | [`amostrar_bpsad.py`](../../scripts/experimentos/amostrar_bpsad.py), [`validar_bpsad.py`](../../scripts/experimentos/validar_bpsad.py), JSON de amostragem e avaliação, origem/licença, comando e ambiente | Cada geração de amostra; ML e responsável pela proveniência; QA verifica antes de comparar | Seed não é inferida do CSV. Registrar seed, cotas, algoritmo, versão, fração e hash do corpus quando disponível. Ausência desses campos impede afirmar reprodução independente. Não publicar textos de corpus sem licença. |
| Q1.5: o ganho se sustenta no mesmo conjunto? → diferença BERTweet/baseline e incerteza | `Δacc=100*(accB-accBase)` em pontos percentuais; análogo para F1 macro; IC por bootstrap pareado de grupos (proposta) | Mesma partição, previsões pareadas em ambiente autorizado, parâmetros do bootstrap e seed registrados | Antes da decisão sobre modelo/meta; ML + QA, PO decide | Sem previsões pareadas: IC N/D. Não treinar/ajustar pelo teste; independência do pré-treinamento requer investigação própria. Baseline ajusta TF-IDF e regressão apenas no treino. |
| Q1.6: qual custo no ambiente disponível? → tempo e memória | Tempo final − inicial em s; RSS em GiB (`bytes/1024³`); pico exige instrumento específico | Script, hardware/CPU/GPU, versões, lote, aquecimento e tipo de medição registrados | Cada candidato; ML | Script atual mede wall clock incluindo treino/carregamento e RSS após execução. Não representa benchmark controlado nem pico. **Meta (proposta da PO):** a análise de 50 textos (a busca do Usuário, #120) termina em até 2 min na CPU de referência; acima disso, avaliar lote, GPU ou fila. Valor medido: N/D. |
| Q1.7: o desempenho evolui entre avaliações comparáveis? → M3, variação temporal da acurácia | `M3(t)=A(t)-A(t-1)` em pp, com A em % | Dois resultados temporais identificados; [definição, condições e fonte histórica de M3](#m3-variação-temporal-da-acurácia) | Cada avaliação candidata comparável; ML coleta, QA revisa | Atual N/D; adaptação da definição histórica entre treinamentos depende PO-01b/PO-12. Não é a comparação entre modelos de Q1.5. |

Fonte: Mini-tarefa GQM, §§2.2–2.5, pp. 6–9; código em `src/processamento/classificacao/`; elaboração da equipe.

**G2 — Previsibilidade do projeto:** analisar o trabalho comprometido e concluído em cada Sprint para apoiar o
replanejamento, sob a perspectiva da equipe e da PO. A unidade é a **issue** (D-14): a equipe não estima por
pontos. Os PRs não entram na contagem, embora os milestones do GitHub somem issues e PRs.

**Definições.** Uma issue é **comprometida** com a Sprint S se esteve no milestone S em algum momento; é
**antecipada** se saiu de S para uma Sprint anterior (foi entregue antes); é **carry-over** se saiu de S para uma
Sprint posterior; e é **concluída** em S se terminou fechada como concluída com o milestone S. Uma issue
fechada como "não planejada" conta como **cancelada**. O prazo é a data do milestone, e o fechamento é contado no
horário de Brasília.

**Quadro 6 — G2: questões e métricas de previsibilidade**

| Questão → métrica | Fórmula/unidade | Fonte exigida | Frequência e responsável | Limite → decisão esperada |
|---|---|---|---|---|
| Q2.1: quanto a equipe entrega por Sprint? → issues concluídas e variação contra a média | `Cs` = issues concluídas na Sprint s; `μs` = média de `C` nas Sprints anteriores encerradas; `δs = 100*(Cs-μs)/μs` em %, **somente com pelo menos 3 Sprints anteriores** e `μs > 0` | Retrato do GitHub (`docs/metricas/dados/`), gerado por `scripts/metricas_sprints.py coletar` | No fechamento de cada Sprint; Renato (SM) coleta, Héllen (PO) analisa | Com menos de 3 Sprints anteriores: N/D. `δs` abaixo de −20% em **duas Sprints seguidas** aciona replanejamento (Visão §2.6); um único desvio é registrado e explicado na revisão. Acima de +20%, conferir se a Sprint recebeu issues pequenas ou antecipadas antes de concluir que a capacidade aumentou. |
| Q2.2: como varia o trabalho restante? → burndown por issues | `R(d)` = issues comprometidas até o dia d e ainda abertas no fim de d; `E(d)` = escopo até o dia d; ideal `E(início)*(1-d/D)` | Eventos de entrada no milestone e de fechamento, com data e hora do GitHub | Diário durante a Sprint, lido na daily e na revisão; Renato | Escopo que cresce no meio da Sprint aparece separado, sem esconder a entrada de issues novas. Nas Sprints 1 a 4, os milestones foram replanejados (a 1 e a 2 vencem juntas em 03/11; a 3 foi criada no próprio prazo), e o burndown diário fica N/D. |
| Q2.3: a Sprint cumpriu o que comprometeu? → cumprimento e pontualidade | Cumprimento = `100 * concluídas / (comprometidas - antecipadas)`; pontualidade = `100 * concluídas até o prazo / concluídas` | O mesmo retrato | No fechamento de cada Sprint; Renato coleta, Héllen analisa | **Faixas de cumprimento:** **≥ 90%** adequada (manter o planejamento); **70% a 89,9%** atenção (registrar a causa na revisão); **50% a 69,9%** desvio (reduzir o compromisso da Sprint seguinte e revisar dependências); **abaixo de 50%** crítica (replanejar com a PO antes da Sprint seguinte). A pontualidade baixa com cumprimento alto indica entrega atrasada dentro do mesmo milestone, que também é registrada. |
| Q2.4: as medidas são confiáveis? → completude da coleta | `issues com milestone e estado final / issues da Sprint`, somente se o denominador for maior que zero | O mesmo retrato e a revisão da Sprint | Na revisão; Renato e QA | Issue sem milestone (épicos) fica fora da conta e não vira zero. Mudança de milestone sem registro é tratada como entrada na Sprint final. |

Fonte: Mini-tarefa GQM, §§3.2–3.4, pp. 10–13; Visão v1.0.0, §2.6; decisão D-14 (#86); elaboração da equipe.

**Resultados.** Os valores por Sprint estão em [`velocidade_equipe.csv`](velocidade_equipe.csv), com os gráficos
[`issues_por_sprint.svg`](graficos/issues_por_sprint.svg) e os burndowns das Sprints 5 a 7 em
[`graficos/`](graficos/). A análise escrita de cada Sprint está em
[REGISTRO_E_ANALISE.md](REGISTRO_E_ANALISE.md).

**G3 — Qualidade verificável do software:** analisar testes e defeitos para apoiar
decisões de revisão e integração, sob a perspectiva QA/equipe, por SHA.

**Quadro 7 — G3: questões e métricas da qualidade do software**

| Questão → métrica | Fórmula/unidade | Fonte exigida | Frequência e responsável proposto | Limite → decisão esperada |
|---|---|---|---|---|
| Q3.1: a suíte aplicável executa? → PASS/FAIL/ERROR/SKIP | Contagens do pytest por execução, SHA e ambiente | Log, JUnit e [relatório](../qa/inspecao/RELATORIO_EXECUCAO.md) | Cada PR e push em developer; autor executa e QA verifica | SKIP é pendência de execução. Nenhum limiar autoriza ignorar falhas; distinguir serviços reais de mocks. |
| Q3.2: que código foi exercitado? → cobertura de linhas | `linhas cobertas/linhas executáveis` em `src`, com denominador >0 | pytest-cov/coverage, versão e módulos ausentes | Mesma execução de Q3.1; QA | Não mede acurácia, segurança, qualidade de asserts nem cobertura de scripts fora de src. **Meta (proposta da PO): pelo menos 90% em `src`**, sem queda de mais de 2 pontos percentuais entre Sprints; a CI de 28/11 registra 93%. Usar lacunas por módulo para priorizar cenários. |
| Q3.3: defeitos tiveram reteste? → cadeia de evidência | Registro por defeito de falha → correção → execução posterior | [Defeitos e correções](../qa/inspecao/DEFEITOS_E_CORRECOES.md), PR, teste e log | Cada correção; autor + QA | Antes sem log: N/D para reprodução do defeito. CI verde do conjunto não prova execução do produto com todos os serviços. |

Fonte: plano de testes e relatório de execução (`docs/qa/inspecao/`); elaboração da equipe.

Complementos às questões históricas de qualidade e usabilidade:

**Quadro 8 — Complementos de qualidade e usabilidade**

| Objetivo → questão → métrica | Fórmula / fonte | Frequência / responsável proposto | Limites / decisão esperada |
|---|---|---|---|
| G3/Q3.4 / O2-Q2 histórico → incidência de defeitos → 2.2 defeitos por issue concluída | `defeitos na Sprint / issues concluídas na Sprint`. **Defeito** = PR de correção integrado (título com `fix` ou "corrige") ou item do registro de defeitos; um PR do tipo `docs` que só corrige texto não conta como defeito (regra aplicada a todas as Sprints em 30/11/2026, PR #146); separar os corrigidos na revisão (PR para a branch da funcionalidade) dos corrigidos após a integração. Fonte: `qualidade_por_sprint.csv` | Fim de Sprint; QA e desenvolvedores | Denominador zero/aceite ausente: N/D. Sem contar funcionalidade futura como defeito. Critério histórico: queda e nenhum crítico aberto; cadastro/estados datados são necessários para avaliar. |
| G3/Q3.5 / O2-Q3 histórico → evolução de débito → 2.3 issues técnicas adiadas | Contar issues abertas com rótulo de débito técnico no snapshot de fechamento | Refinamento/Planning e snapshot no fim da Sprint; SM/equipe | Rótulo e data de referência precisam de definição; dados atuais N/D. **Meta (proposta da PO): o número de issues de débito técnico abertas não cresce por duas Sprints seguidas**; se crescer, reservar capacidade da Sprint seguinte para pagá-lo. Não rotular itens retroativamente para fabricar série. |
| G4/Q4.1: validar usabilidade/confiança do dashboard, perspectiva usuário/PO → O3-Q1 → 3.1 sucesso em tarefas | `tarefas concluídas corretamente sem ajuda / tentativas válidas * 100`; idem por tarefa; planilha anonimizada de observação | Cada sessão de candidato de UI; PO, frontend e QA | Denominador zero: N/D. Roteiro histórico: distribuição, predominância, filtro de período, sentimento e resumo; duas últimas só se implementadas. Metas históricas 85% global/70% por tarefa preservadas, fundamento pendente; nenhuma sessão atual. Corrigir obstáculos observados e repetir. |
| G4/Q4.2 → O3-Q2 → concordância de usuário com previsão (proposta nova) | `julgamentos concordantes / pares texto-julgamento válidos * 100`; registrar tamanho, amostragem, rótulos, discordâncias e revisão de instrução | Sessão com textos controlados; PO/QA/ML | **Meta (proposta da PO): concordância de pelo menos 70%**, o mesmo corte de concordância usado na validação dos rótulos; valor medido N/D. Definir protocolo e agregação entre avaliadores, proteger dados e não publicar identidades. Não equivale a verdade anotada independente; usar discordâncias para investigar confiança e comunicação. |

Fonte: Visão v1.0.0, §5.1, pp. 30–32; elaboração da equipe.


## Procedimento de coleta e interpretação

1. Antes do experimento, congelar SHA, origem/licença dos dados, domínio, hash,
   partição, versões (incluindo revisão de pesos/tokenizador), comandos e hardware.
   O carregador atual identifica o checkpoint por nome, sem fixar revisão; registrar
   essa limitação. Preservar JSON de amostragem junto do CSV local.
2. Executar baseline e, em ambiente preparado para ML, BERTweet nos mesmos textos.
   Registrar erros e ausências. CI com analisador simulado verifica software, sem
   produzir métrica de qualidade do modelo.
3. Conferir suporte, eixos e somas da matriz; derivar medidas sem dividir por zero.
   Registrar resultados em [REGISTRO_E_ANALISE.md](REGISTRO_E_ANALISE.md), incluindo
   se são declaração do autor, conferência aritmética ou reprodução independente.
4. Discutir BPSAD (avaliações de produtos, notas convertidas em sentimento) separado
   de tweets: queda em BPSAD não determina desempenho em redes sociais. Desbalanceamento
   e possível sobreposição com pré-treinamento limitam generalização. A revisão
   de RNF01 depende de recomendação de ML/QA e decisão formal da PO (#85/#86).
5. No fechamento de cada Sprint, rodar `scripts/metricas_sprints.py coletar` e `gerar`, versionar o retrato e o
   CSV e escrever a análise da Sprint no [registro](REGISTRO_E_ANALISE.md), com a decisão tomada. O progresso é
   contado por issues concluídas (D-14); a equipe não estima por pontos.

## Atendimento ao formulário

O formulário do professor, Quadro 6 (métricas, itens i–iv), pede plano, estrutura
GQM, coleta e análise. Este documento cobre a definição; o registro vinculado
expõe as coletas disponíveis e ausentes. A versão local consultada foi
`Formulario Inspeção_professor.pdf`, seções de métricas e testes; identificação
e hash estão no [relatório de execução](../qa/inspecao/RELATORIO_EXECUCAO.md).
Responsáveis e frequências seguem os papéis da equipe; as metas marcadas como "proposta da PO" passam a valer
com o aceite da PO nesta versão.
