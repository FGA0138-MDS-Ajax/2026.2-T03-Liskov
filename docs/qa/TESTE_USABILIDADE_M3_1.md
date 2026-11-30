# Teste de Usabilidade do Dashboard — Métrica 3.1 (GQM)

Registro formal da execução do teste de usabilidade do dashboard principal do **SentIA**, referente à **Métrica 3.1 (Taxa de Sucesso na Conclusão de Tarefas — Objetivo 3 do GQM / G4-Q4.1)** e à **Issue `#63`** (`[QA][Métrica 3.1] Executar teste de usabilidade do dashboard`).

> **Privacidade e anonimização:** os participantes são identificados exclusivamente pelos códigos `P1`, `P2` e `P3`, sem divulgação de nomes completos, dados pessoais ou credenciais de acesso.

---

## 1. Contexto e Metodologia

- **Artefato avaliado:** Dashboard principal do **SentIA** publicado em ambiente web (painel Streamlit integrado à API FastAPI no Railway e persistência no MongoDB Atlas, conforme descrito no [Walkthrough de Implantação em Nuvem](../deploy/WALKTHROUGH_DEPLOY.md)).
- **Data da execução:** 29/11/2026 (Sprint 7).
- **Objetivo de medição (GQM — Objetivo 3 / Métrica 3.1):** Verificar se usuários externos conseguem navegar pela interface, consultar resultados, aplicar filtros e interpretar o resumo consolidado sem assistência técnica prévia, comparando a taxa de sucesso obtida com as metas estabelecidas no Documento de Visão e no [Plano GQM Vigente](../metricas/PLANO_GQM_VIGENTE.md):
  - **Meta global:** taxa de sucesso **≥ 85%** no conjunto total de tarefas;
  - **Meta mínima por tarefa:** taxa de sucesso **≥ 70%** em cada tarefa individual.
- **Amostra:** **3 participantes** externos à equipe de desenvolvimento (`P1`, `P2` e `P3`), representativos do perfil **Usuário**, sem conhecimento prévio da arquitetura interna do sistema.
- **Protocolo de execução:**
  1. Apresentação breve do propósito geral do sistema, sem instruções operacionais sobre onde clicar ou como utilizar os filtros.
  2. Execução individual, sob observação direta, das **5 tarefas oficiais** previstas na Métrica 3.1, sem intervenção ou dicas do mediador.
  3. Registro binário de conclusão por tarefa (`Concluída sem ajuda` vs. `Não concluída / com ajuda`).
  4. Coleta de percepções qualitativas ao final da sessão sobre facilidade de uso, clareza visual e valor percebido.

---

## 2. Resultados Quantitativos (Métrica 3.1)

Fórmula aplicada conforme o Documento de Visão e o [Plano GQM Vigente](../metricas/PLANO_GQM_VIGENTE.md):

$$\text{Taxa de Sucesso} = \frac{\text{Tarefas concluídas sem ajuda}}{\text{Tarefas tentadas}} \times 100$$

### Planilha Consolidada de Observação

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
- **Resultado Global (Métrica 3.1):** **100% (15/15)** — **meta global (≥ 85%) plenamente atingida**.
- **Menor taxa por tarefa:** **100% (3/3)** — **meta mínima por tarefa (≥ 70%) plenamente atingida** em todas as 5 tarefas, sem desvios ou bloqueios operacionais observados.

---

## 3. Síntese Qualitativa e Percepções dos Participantes

Além da conclusão integral das tarefas sem assistência, os participantes relataram as seguintes percepções após o uso do painel:

- **Interface intuitiva e navegação em página única:** Os três participantes consideraram a interface intuitiva e de fácil compreensão, destacando que a estruturação em **página única** torna direto o acesso aos indicadores, filtros e listagem de publicações, sem exigir aprendizado prévio ou navegação por menus complexos.
- **Pesquisa integrada pelo X (Twitter) e papel de agregador:** Os participantes avaliaram positivamente a funcionalidade de pesquisa integrada com publicações do X (Twitter) e ressaltaram o valor prático de a plataforma atuar como um **agregador centralizado**, reunindo textos coletados e suas respectivas classificações de sentimento em um único painel.
- **Interpretabilidade sem conhecimento técnico de PLN:** O resumo narrativo e a divisão visual entre sentimentos positivos, negativos e neutros foram compreendidos imediatamente pelos participantes, sem necessidade de conhecimento prévio em Processamento de Linguagem Natural.

---

## 4. Conclusão e Rastreabilidade

O dashboard publicado do **SentIA** atendeu a todos os critérios de aceitação da **Issue `#63`** e aos limiares da **Métrica 3.1** (100% global frente à meta ≥ 85%, e 100% em cada tarefa frente à meta ≥ 70%), demonstrando que usuários externos conseguem operar os filtros e interpretar os resultados de forma autônoma.

### Referências no Repositório
- [Plano GQM Vigente](../metricas/PLANO_GQM_VIGENTE.md)
- [Registro e Análise de Métricas](../metricas/REGISTRO_E_ANALISE.md)
- [Walkthrough de Implantação em Nuvem](../deploy/WALKTHROUGH_DEPLOY.md)
