# Evidência complementar — Issue #112 / T-03 / casos T08a e T08b (BERTweet real)

**Data da execução:** 29/11/2026 (timestamp UTC `2026-11-30T02:22Z–02:24Z`)
**Responsáveis:** Ricardo e Gabriel
**Issue:** [#112 — Execução e registro dos testes para a documentação final](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/112)
**Tarefa:** T-03 — dividir T08 em T08a e T08b e executar ambos
**Base de código:** `developer`, commit `5813df516794dad2df80c8576b4ac421cb568849`

## 1. Objetivo e divisão do T08

Por solicitação docente e para sanar o defeito **DEF-042** (alto), o caso de teste histórico **T08** foi dividido em dois casos independentes:

- **T08a (RF07 / US07 — inferência funcional com pesos reais):** valida o carregamento do checkpoint fixado do BERTweet (`pysentimiento/bertweet-pt-sentiment`, revisão `726612815d49447cbfe3f55bbfc2993c1f5fad10`) e o contrato de saída (`prever` e `prever_com_probabilidades`) em lote, texto isolado e lista vazia, preservando negações, menções, URLs e emojis.
- **T08b (RNF01 / US08 — avaliação empírica de desempenho):** mede **acurácia, precisão, revocação, F1 por classe, F1 macro e matriz de confusão** no conjunto de avaliação definido pela decisão **D-03** (teste PC1 do BPSAD, 2.000 textos, `seed 42`), confrontando o resultado com a meta de acurácia ≥ 80%.

Esta evidência complementa a inspeção original de 14/11/2026 e não substitui nem altera os registros históricos daquela data.

## 2. Ambiente de execução

- **SO:** Windows 11 (`Windows-11-10.0.26300-SP0`)
- **Python:** `3.12.10`
- **Dispositivo:** `cpu` (`SENTIA_DISPOSITIVO` padrão)
- **Bibliotecas:** `torch 2.15.0+cpu`, `transformers 5.22.2`, `pysentimiento 0.7.3`, `huggingface-hub 2.4.0`, `scikit-learn 1.9.1`, `pandas 3.1.1`, `psutil 7.2.2`, `pytest 9.2.0`
- **Checkpoint fixado:** `pysentimiento/bertweet-pt-sentiment` @ `726612815d49447cbfe3f55bbfc2993c1f5fad10` (R-08 / #110)

## 3. T08a — Inferência com pesos reais

Execução direta sobre `ClassificadorBertweet()` (`src/processamento/classificacao/bertweet.py`) em lote de 6 textos (cobrindo positivo, negativo, neutro, negação e tweet com menção/URL/emoji), além de texto isolado (`prever(str)`) e coleção vazia (`prever_com_probabilidades([])`).

- **Tempo de carregamento dos pesos:** `2,6801 s`
- **Tempo de inferência do lote (6 textos):** `0,0423 s`
- **Validações de contrato:** rótulos padronizados (`positivo`, `negativo`, `neutro`), probabilidades em `[0, 1]`, soma igual a `1,0`, sentimento igual ao `argmax`, preservação de quantidade e lista vazia retornando `[]`.

| Caso | Texto | Sentimento | P(positivo) | P(negativo) | P(neutro) |
|---|---|---|---:|---:|---:|
| `positivo_simples` | Adorei o atendimento! | `positivo` | 0,992056 | 0,002064 | 0,005880 |
| `negativo_simples` | A entrega atrasou muito. | `negativo` | 0,006135 | 0,932464 | 0,061401 |
| `neutro_simples` | O produto chegou hoje. | `neutro` | 0,084577 | 0,036446 | 0,878978 |
| `negacao` | Não gostei do serviço, foi péssimo. | `negativo` | 0,003906 | 0,992126 | 0,003968 |
| `tweet_com_mencao_url_emoji` | @sentia adorei o resultado! 😊 https://exemplo.com/teste | `positivo` | 0,992774 | 0,001646 | 0,005579 |
| `misto_neutro` | O pedido foi entregue na quinta-feira às 14h. | `neutro` | 0,030602 | 0,017466 | 0,951932 |

- **Resultado T08a:** **PASS** (Reparos: `0`; Ciclos: `1`).
- **Artefato bruto:** [`t08a-inferencia-real.json`](t08a-inferencia-real.json).

## 4. T08b — Desempenho no conjunto da D-03 (teste PC1 do BPSAD)

**Comando executado:**

```powershell
python -m scripts.experimentos.validar_bpsad --entrada data/BPSAD/amostra_pc1.csv --saida docs/qa/inspecao/evidencias/t08-bertweet-real-2026-11-29/t08b-avaliacao-d03.json --bertweet
```

**Dados avaliados (D-03):**

- Arquivo: `data/BPSAD/amostra_pc1.csv`
- SHA-256: `607fd459fdf7cb1721d154dce7322d9256d9dcd9d4cc712ccc589907eeb659b6`
- Partição de teste: `2.000` registros (`1.371` positivo, `319` negativo, `310` neutro; `seed 42`)
- Tamanho do lote: `32`

### 4.1 BERTweet original (modelo em produção na API — revisão `726612815d49447cbfe3f55bbfc2993c1f5fad10`)

- **Acurácia:** `67,70%` (`0,6770`) — **abaixo da meta RNF01 (≥ 80%)**
- **F1 macro:** `55,43%` (`0,5543`)
- **Tempo de execução (inclui carregamento):** `76,39 s` | **RSS final:** `1,09 GB`

| Classe | Precisão | Revocação | F1-score | Suporte |
|---|---:|---:|---:|---:|
| `positivo` | 85,21% (0,8521) | 75,20% (0,7520) | 79,89% (0,7989) | 1.371 |
| `negativo` | 52,42% (0,5242) | 78,06% (0,7806) | 62,72% (0,6272) | 319 |
| `neutro` | 23,49% (0,2349) | 23,87% (0,2387) | 23,68% (0,2368) | 310 |
| **Média macro** | **53,71%** | **59,04%** | **55,43%** | **2.000** |

**Matriz de confusão (linhas = real, colunas = previsto; ordem `positivo`, `negativo`, `neutro`):**

| Real \ Previsto | Positivo | Negativo | Neutro | Suporte |
|---|---:|---:|---:|---:|
| Positivo | 1.031 | 136 | 204 | 1.371 |
| Negativo | 33 | 249 | 37 | 319 |
| Neutro | 146 | 90 | 74 | 310 |

### 4.2 Baseline comparativo offline (TF-IDF + Regressão Logística, treino 8.000 PC1)

- **Acurácia:** `70,10%` (`0,7010`) | **F1 macro:** `59,65%` (`0,5965`) | **Tempo:** `0,65 s`

| Classe | Precisão | Revocação | F1-score | Suporte |
|---|---:|---:|---:|---:|
| `positivo` | 85,61% (0,8561) | 77,68% (0,7768) | 81,45% (0,8145) | 1.371 |
| `negativo` | 56,64% (0,5664) | 65,52% (0,6552) | 60,76% (0,6076) | 319 |
| `neutro` | 33,07% (0,3307) | 41,29% (0,4129) | 36,73% (0,3673) | 310 |

- **Resultado T08b:** **FAIL** frente à meta RNF01 (`acurácia ≥ 80%`).
- **Reparos / Ciclos:** `1` tentativa de reparo por ajuste fino na issue #103 (PR #109 — elevou a acurácia no PC1 para `77,80%`, ainda abaixo de 80%, com regressão de `83,90%` para `64,87%` no TweetSentBR); `2` ciclos completos de avaliação (avaliação original #85 / ajuste fino #103 + reprodução formal de QA com checkpoint fixado em 29/11/2026). Conforme decisão **D-03** da PO (#86), o modelo original permanece na API e novos refinamentos ficam como trabalho futuro.
- **Artefato bruto:** [`t08b-avaliacao-d03.json`](t08b-avaliacao-d03.json).

## 5. Suíte automatizada de apoio

**Comando executado:**

```powershell
python -m pytest tests/test_classificacao.py tests/test_avaliacao.py tests/test_bertweet_dispositivo.py tests/test_experimentos_bpsad.py -v
```

- **Resultado:** `88 passed, 0 failed, 0 skipped` em `8,70 s`.
- **Log:** [`pytest-t08.log`](pytest-t08.log).

## 6. Alcance e limitações

Esta execução comprova:
- carregamento e inferência reais do `ClassificadorBertweet` com o checkpoint fixado pela revisão `726612815d49447cbfe3f55bbfc2993c1f5fad10` (**T08a — PASS**);
- medição reproduzível de acurácia, precisão, revocação, F1 por classe, F1 macro e matriz de confusão no conjunto da D-03 (**T08b — FAIL** quanto à meta de 80%, com números idênticos aos registrados em `docs/resultados_bpsad/avaliacao_pc1_final.json`).

Ressalvas metodológicas:
- a independência do conjunto de teste em relação ao pré-treinamento do checkpoint público não é comprovada;
- a execução foi feita em CPU local e não substitui validação ponta a ponta com API + MongoDB + navegador.
