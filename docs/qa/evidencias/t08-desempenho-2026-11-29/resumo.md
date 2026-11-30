**Resultado: meta atingida** — 99.75% das 2000 requisições em até 2 s (p95 = 1.350 s, 0 erros).

| Rota | Requisições | Erros | Mediana (s) | p95 (s) | Máximo (s) | Até 2 s |
|---|---:|---:|---:|---:|---:|---:|
| /analises | 500 | 0 | 0.635 | 1.178 | 1.815 | 100.00% |
| /analises/resumo | 500 | 0 | 0.601 | 1.200 | 1.449 | 100.00% |
| /analises/termos | 500 | 0 | 0.951 | 1.638 | 2.118 | 99.00% |
| /analises/evolucao | 500 | 0 | 0.652 | 1.191 | 1.695 | 100.00% |

| Filtro | Requisições | Erros | Mediana (s) | p95 (s) | Máximo (s) | Até 2 s |
|---|---:|---:|---:|---:|---:|---:|
| sem filtro | 400 | 0 | 0.742 | 1.596 | 2.084 | 99.50% |
| período | 400 | 0 | 0.675 | 1.231 | 1.612 | 100.00% |
| sentimento | 400 | 0 | 0.724 | 1.384 | 2.058 | 99.50% |
| assunto | 400 | 0 | 0.749 | 1.338 | 2.118 | 99.75% |
| combinado | 400 | 0 | 0.680 | 1.218 | 1.392 | 100.00% |
