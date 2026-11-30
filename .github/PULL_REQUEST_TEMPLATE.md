## Objetivo

Issue vinculada: #

Problema resolvido e comportamento resultante:

## Implementação

- Funcionalidades implementadas:
- Arquivos principais:
- Dependências adicionadas/alteradas (e motivo):
- Mudanças em contratos:
- Impacto no frontend / API / banco / ML:

## Validação

- Comandos e resultados (passed / failed / skipped):
- Evidências e limitações dos mocks:
- Pendências:
- Aprovação da PO quando aplicável (escopo, produto, privacidade ou licença):

## Evidência de Falha (obrigatório em PRs corretivos / `fix`)

> Se este PR **não** corrige um defeito, pode remover ou marcar esta seção como N/A. Nunca invente logs para defeitos históricos sem evidência preservada — registre a ausência quando aplicável.

- Issue ou defeito relacionado:
- Comportamento esperado:
- Comportamento observado:
- Log original da falha (antes da correção):
- Passos para reprodução:
- Teste que valida a correção:
- Resultado da execução após a correção:
- SHA do commit testado:
- Referência ao PR corretivo:

## Checklist QA

- [ ] Branch própria, com base e destino corretos.
- [ ] Testes relevantes executados; falhas e skips explicados.
- [ ] Novos testes classificados com `@pytest.mark.unit`, `integration` ou `component`.
- [ ] Em PR corretivo (`fix`), seção **Evidência de Falha** preenchida com log original (ou ausência justificada).
- [ ] `uv sync --locked`, lint aplicável e `git diff --check` verificados.
- [ ] Contratos e documentação atualizados quando necessário.
- [ ] Sem segredos, dados privados ou novos datasets reais.
- [ ] Dados mock identificados e integração real distinguida dos testes offline.
- [ ] CI verificada no SHA relevante.
- [ ] Critérios da issue revisados; aceite da PO registrado quando aplicável.
