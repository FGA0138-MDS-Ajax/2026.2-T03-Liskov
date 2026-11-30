# Teste de Usabilidade do Dashboard — Métrica 3.1 (GQM)

Registro da execução do teste de usabilidade do dashboard principal do **SentIA**, referente à **Métrica 3.1 (Taxa de Sucesso na Conclusão de Tarefas — Objetivo 3 do GQM / G4-Q4.1)** e à **Issue `#63`** (`[QA][Métrica 3.1] Executar teste de usabilidade do dashboard`).

> **Privacidade e anonimização:** os participantes são identificados exclusivamente pelos códigos `P1`, `P2` e `P3`, sem divulgação de nomes completos, dados pessoais ou credenciais de acesso.

---

## 1. Contexto e Metodologia

- **Artefato avaliado:** Dashboard principal do **SentIA** publicado em ambiente web (painel Streamlit integrado à API FastAPI no Railway e persistência no MongoDB Atlas, conforme descrito no [Walkthrough de Implantação em Nuvem](../deploy/WALKTHROUGH_DEPLOY.md)).
- **Data da execução:** 29/11/2026 (Sprint 7).
- **Objetivo de medição (GQM — Objetivo 3 / Métrica 3.1):** Verificar se usuários externos conseguem navegar pela interface, consultar resultados, aplicar filtros e interpretar o resumo consolidado sem assistência técnica prévia, comparando a taxa de sucesso obtida com as metas estabelecidas no Documento de Visão e no [Plano GQM Vigente](../metricas/PLANO_GQM_VIGENTE.md):
  - **Meta global:** taxa de sucesso **≥ 85%** no conjunto total de tarefas;
  - **Meta mínima por tarefa:** taxa de sucesso **≥ 70%** em cada tarefa individual.
- **Amostra:** **3 participantes** externos à equipe de desenvolvimento (`P1`, `P2` e `P3`), representativos do perfil **Usuário**, sem conhecimento prévio da arquitetura interna do sistema.
- **Como o teste foi feito:** em 29/11/2026, os três participantes usaram o painel publicado e executaram as **5 tarefas da Métrica 3.1**, acompanhados pelo mediador (Renato), depois de uma apresentação breve do propósito do sistema, sem instruções sobre onde clicar.
- **Registro retrospectivo:** **as sessões não foram registradas no momento em que aconteceram.** A planilha da seção 2 foi preenchida **no mesmo dia, depois das sessões**, a partir da observação do mediador e da confirmação dos participantes. Não houve medição de tempo.

---

## 2. Resultados Quantitativos (Métrica 3.1)

Fórmula aplicada conforme o Documento de Visão e o [Plano GQM Vigente](../metricas/PLANO_GQM_VIGENTE.md):

$$\text{Taxa de Sucesso} = \frac{\text{Tarefas concluídas sem ajuda}}{\text{Tarefas tentadas}} \times 100$$

### Planilha (registro retrospectivo de 29/11/2026)

Todas as células abaixo vêm do registro retrospectivo descrito na seção 1. Uma tarefa que não pudesse ser confirmada
seria marcada como "não registrada" e sairia do denominador; nenhuma ficou nessa situação.

| Código | Tarefa Oficial | Requisito | `P1` | `P2` | `P3` | Taxa de Sucesso | Meta | Status |
|---|---|---|---|---|---|---|---|---|
| **T1** | Visualizar a distribuição dos sentimentos | `RF14` | Concluída | Concluída | Concluída | **100%** (3/3) | ≥ 70% | **Aprovada** |
| **T2** | Identificar o sentimento predominante | `RF14` | Concluída | Concluída | Concluída | **100%** (3/3) | ≥ 70% | **Aprovada** |
| **T3** | Aplicar um filtro de período | `RF11` | Concluída | Concluída | Concluída | **100%** (3/3) | ≥ 70% | **Aprovada** |
| **T4** | Filtrar resultados por classe de sentimento | `RF12` | Concluída | Concluída | Concluída | **100%** (3/3) | ≥ 70% | **Aprovada** |
| **T5** | Explicar o resumo exibido no painel | `RF15` | Concluída | Concluída | Concluída | **100%** (3/3) | ≥ 70% | **Aprovada** |
| **Global** | **Total Consolidado (Métrica 3.1)** | — | **5/5** | **5/5** | **5/5** | **100% (15/15)** | **≥ 85%** | **Aprovada** |

### Síntese Numérica

- **Tarefas tentadas:** 15 (5 tarefas × 3 participantes).
- **Tarefas concluídas corretamente sem ajuda:** 15.
- **Resultado Global (Métrica 3.1):** **100% (15/15)** no registro retrospectivo, acima da meta global (≥ 85%).
- **Menor taxa por tarefa:** **100% (3/3)**, acima da meta mínima por tarefa (≥ 70%) nas 5 tarefas.

---

## 3. Síntese Qualitativa e Percepções dos Participantes

Além da conclusão integral das tarefas sem assistência, os participantes relataram as seguintes percepções após o uso do painel:

- **Interface intuitiva e navegação em página única:** Os três participantes consideraram a interface intuitiva e de fácil compreensão, destacando que a estruturação em **página única** torna direto o acesso aos indicadores, filtros e listagem de publicações, sem exigir aprendizado prévio ou navegação por menus complexos.
- **Pesquisa integrada pelo X (Twitter) e papel de agregador:** Os participantes avaliaram positivamente a funcionalidade de pesquisa integrada com publicações do X (Twitter) e ressaltaram o valor prático de a plataforma atuar como um **agregador centralizado**, reunindo textos coletados e suas respectivas classificações de sentimento em um único painel.
- **Interpretabilidade sem conhecimento técnico de PLN:** O resumo narrativo e a divisão visual entre sentimentos positivos, negativos e neutros foram compreendidos imediatamente pelos participantes, sem necessidade de conhecimento prévio em Processamento de Linguagem Natural.

---

## 4. Conclusão e Rastreabilidade

**Resultado:** 100% (15/15) no registro retrospectivo, acima da meta de 85% no total e de 70% por tarefa.

**Limitação:** amostra mínima (3 participantes), registro feito depois das sessões e sem medição de tempo. O resultado indica que pessoas de fora da equipe conseguiram usar os filtros e interpretar os resultados, mas não tem a mesma força de um registro feito durante as sessões. Repetir o teste com registro durante as sessões e com a Métrica 3.2 (concordância com a classificação, não medida aqui) fica como trabalho futuro.

### Referências no Repositório
- [Plano GQM Vigente](../metricas/PLANO_GQM_VIGENTE.md)
- [Registro e Análise de Métricas](../metricas/REGISTRO_E_ANALISE.md)
- [Walkthrough de Implantação em Nuvem](../deploy/WALKTHROUGH_DEPLOY.md)
