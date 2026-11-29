# T14 a T17: validação do dashboard integrado (#32)

Execução em 28/11/2026, na `developer` em `7a1baf0`, depois do merge do PR #126. Nessa versão, o
painel já tem o layout de alta fidelidade, a #113, a #120 e a #121 com a #30.

## Resultado

| Caso | Requisito | O que foi verificado | Resultado |
|---|---|---|---|
| **T14** Dashboard | RF13 / US14 | Indicadores (total, percentual e "N texto(s)" por sentimento), "Última análise (UTC)", listagem com os textos e sentimentos esperados, na ordem pública, e aviso dos textos sem data quando há período (D-04) | **PASS** |
| **T15** Gráficos | RF14 / US15 | Distribuição (quantidade e percentual por sentimento, iguais aos indicadores); evolução no período com a soma igual à dos textos datados do filtro, um ponto por mês com texto e a legenda dos textos sem data | **PASS** |
| **T16** Resumo | RF15 / US16 | Texto "Total de N análises" com a mesma distribuição; selo do sentimento predominante; estado vazio sem predominância | **PASS** |
| **T17** Termos frequentes | RF16 / US17 | Só os textos do filtro; sem as palavras do assunto, menções e links; estado vazio quando não há palavra. A #30 foi entregue em barras, no lugar da nuvem (D-08) | **PASS** |
| Consistência | Critério 2 da #32 | As seções batem entre si e com a base em 24 combinações (3 assuntos × 2 períodos × 4 sentimentos) e ao alternar os filtros na mesma sessão (aplicar, trocar, remover só o assunto pela etiqueta, limpar) | **PASS** |
| Estados | Critério 3 da #32 | Vazio (assunto sem textos, sozinho e com outros filtros); banco indisponível (503 → "A API está no ar, mas o banco de dados está indisponível."); API fora do ar ("Não foi possível conectar à API…"). Nenhum quebra a tela | **PASS** |
| Responsividade | Critério 3 da #32 | Não verificável pelo `AppTest`. Coberta pelo T18 nos dois temas: 64 de 64 capturas, em [`../../../frontend/evidencias/t18-2026-11-27-temas/`](../../../frontend/evidencias/t18-2026-11-27-temas/) (PR #125) | **PASS (pelo T18)** |

Nenhum critério ficou reprovado ou bloqueado.

## Como foi feito

### 1. Teste automatizado com base conhecida
- **Arquivo:** [`tests/test_qa_dashboard_mongodb.py`](../../../../tests/test_qa_dashboard_mongodb.py), com 36 testes.
- **Montagem:** o painel roda no `AppTest`, no modo `api`. O HTTP vai para a **API FastAPI real** (`TestClient`), que
  consulta um **MongoDB real** com 12 análises conhecidas, num banco descartável. Nada é simulado entre o painel e o
  banco; só os testes de falha simulam o banco fora do ar ou a conexão recusada.
- **Oráculo:** cada tela é comparada com um resultado esperado calculado no próprio teste. Os assuntos de cada texto
  são escritos à mão na base, para o oráculo não reusar a regra que está sendo testada.
- **Os testes pegam erros:** com os termos ignorando o filtro, 23 testes falharam; com a evolução ignorando o filtro,
  22 falharam. As duas mudanças foram desfeitas.
- **Log:** [`pytest-t14-t17.txt`](pytest-t14-t17.txt), com 36 aprovados.

### 2. Conferência na base real local
- **Script:** [`scripts/conferir_dashboard_base_real.py`](../../../../scripts/conferir_dashboard_base_real.py), que só
  lê o banco.
- **Base:** 9.292 análises, 761 com data de publicação.
- **Comparação:** o painel, ligado à API e ao MongoDB reais, contra uma contagem independente em Python sobre os
  documentos crus. O assunto usa a regra de `busca_textual.corresponde`, texto a texto, e não a consulta do MongoDB.
- **Combinações:** 8 assuntos (incluindo um inexistente e um com acento e maiúscula, "Ônibus") × 2 períodos × 4
  sentimentos.
- **Resultado:** **72 combinações, nenhuma divergência** no total, na distribuição, nos termos, na evolução e no estado
  vazio. Saída completa em [`conferencia-base-real.txt`](conferencia-base-real.txt).

### 3. Suíte completa
`make check`: **1.202 aprovados**, lint sem erros e `uv lock --check` ok.

## Ambiente

- Linux, Python 3.11, `uv.lock`, Streamlit 1.67 e MongoDB 7 local (contêiner `sentia-mongo`).
- O BERTweet não participa: o dashboard só lê análises já classificadas.

## Limites

- A responsividade e a aparência foram verificadas no T18, com o Chromium, e não neste teste.
- O `AppTest` executa o script do painel, mas não um navegador. A experiência de uso com pessoas é o teste de
  usabilidade (#63).
