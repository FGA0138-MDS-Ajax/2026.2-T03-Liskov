# Ata de Reunião 05 — Acompanhamento final da Sprint 7

## Informações gerais

| Campo | Informação |
| --- | --- |
| Projeto | SentIA — Análise de Sentimentos |
| Equipe | Liskov — Turma 03 |
| Disciplina | Métodos de Desenvolvimento de Software (MDS) — UnB/FGA, 2026.2 |
| Data | 28/11/2026 (sábado) |
| Horário | A confirmar (horário de Brasília) |
| Duração | Cerca de 43 minutos (gravação) |
| Plataforma | Microsoft Teams |
| Condução | Hellen Clicia Barros Rego (Product Owner) |

**Participantes:** Hellen Clicia Barros Rego, Renato Rodrigues Campos Filho, Gabriel Souza de Matos, Maria Eduarda de Jezus Guimaraes, Juliana Silva Teixeira e Julia Neiva Lima (presença a confirmar).

**Ausentes:**
- **Breno Weber Rabelo:** não pôde comparecer por questões familiares.
- **Ricardo Eduardo da Silva Leal:** não compareceu e não deu nenhuma posição. A PO vai entrar em contato com ele para repassar as pendências.

## 1. Objetivo da reunião

Fazer o acompanhamento final da Sprint 7 antes do congelamento (29/11) e da entrega (30/11), apresentar o painel novo à equipe e combinar o ensaio da apresentação, que não aconteceu na sexta-feira, 27/11. A apresentação da equipe é na quarta-feira, 02/12.

## 2. Demonstração do painel

A PO apresentou o painel com as entregas da Sprint 7:

- **Tema claro e escuro (D-17):** o painel acompanha o tema do sistema e pode ser trocado pelo menu.
- **Termos frequentes (#30, D-08):** entregues como gráfico de barras, no lugar da nuvem de palavras.
- **Pesquisa do Usuário (D-01):** o sistema consulta primeiro a base e, se houver menos de 50 textos sobre o assunto, sugere completar com o X. Exemplos da demonstração:
  - um assunto com 51 textos na base não fez busca no X;
  - um assunto com 8 textos na base foi completado pelo X e chegou a 49;
  - pesquisas repetidas reaproveitam o resultado guardado e não gastam créditos.
- **Evolução no período (D-18), filtros e resumo:** funcionando com os textos pesquisados.
- **Importação de CSV pelo Administrador:** cerca de 8.000 textos importados e classificados. Renato observou que a análise ficou bem mais rápida com a GPU.
- **Administrador:** a meta de textos é configurável, mas está limitada a 100 por causa dos créditos. Numa pesquisa de 100, vieram 55 textos, porque o X só tinha esses tweets recentes. Textos repetidos são descartados.

**Limite diário de buscas no X:** durante a demonstração, a PO não lembrou se o limite era de 10 ou 15 buscas. O valor em vigor é **15 buscas por dia** (D-09, registrada na #86).

A PO pediu cautela nas pesquisas de teste, para não gastar créditos antes da apresentação. Gabriel perguntou onde ver o saldo de créditos; isso será confirmado com o Breno.

Não houve dúvidas sobre o painel.

## 3. Decisões

| Assunto | Decisão |
| --- | --- |
| **Novo dataset de avaliação** | **Não será feito.** Gabriel avaliou que o dataset do Reddit não compensa mais nesta altura do projeto, e a PO concordou. Fica como trabalho futuro. |
| **Ensaio da apresentação** | **Passa para segunda e terça-feira, 30/11 e 01/12**, mais perto da apresentação de 02/12. Será online, não presencial. A apresentação tem 20 minutos. |
| **Ordem da apresentação** | A PO propôs um roteiro: abertura com ela, depois Renato com o projeto e o processo, e em seguida dados, modelo (BERTweet), banco, API e métricas. A ordem não foi fechada; a PO vai organizar a divisão e trazer uma proposta até 29/11, para a equipe chegar a um consenso. |
| **GPU AMD (#102)** | **Ainda não foi resolvido.** O modelo não rodou na GPU AMD do Renato, porque a configuração atual é de CUDA (NVIDIA). Gabriel vai verificar com o Ricardo para que isso não fique só como limitação de escopo. Se não for resolvido até 30/11, fica registrado como débito técnico. |

## 4. Andamento da Sprint 7

| Issue | Situação relatada |
| --- | --- |
| #30 Termos frequentes | Entregue no painel, em barras. |
| #32 Validar dashboard | Renato já testou o dashboard. A validação foi feita; falta marcar e registrar no GitHub. |
| PR aberto pela PO na `developer` | A PO pediu ao Renato que aprove o PR que ela tinha acabado de abrir. |
| #62 Publicação na web | Renato está fazendo o deploy e prevê terminar até 29/11. Depende de o painel estar integrado. |
| #63 Teste de usabilidade | Renato prefere fazer depois do deploy, na segunda-feira, 30/11. A PO pediu que não fique para o dia da entrega e sugeriu testar com pessoas próximas, se necessário. |
| #86 Documentação final | Maria Eduarda e Renato concluíram as suas partes. Gabriel considera concluída a 2.5.2 e vai terminar a sua parte da Visão. Julia está quase terminando. A PO começou a sua parte e falta finalizar. A parte do Ricardo está pendente; a PO vai cobrá-lo. Depois, a PO faz a ABNT e a revisão final. |
| #110 Repositório conforme o plano de GC | Renato fica com a proteção das branches e a política de commits, de acordo com a inspeção. As partes do Breno (R-02 e R-07) serão alinhadas pela PO com ele. A PO pode assumir uma parte que já tinha começado. |
| #111 Métricas | A PO vai finalizar a sua parte junto com a documentação. |
| README e site (MkDocs) | Falta colocar os comandos de instalação do PyTorch para GPU no README. No site, a PO vai incluir as fotos e as tecnologias da equipe, usando como referência o site de outras equipes. Renato vai enviar a foto dele. |

## 5. Perguntas prováveis na apresentação

Renato fez perguntas simulando o professor:

- **"E se o Usuário quiser uma base com 300 textos?"** O limite de 50 para o Usuário existe por causa do custo dos créditos do X. Ampliar exigiria mais créditos e fica como evolução futura.
- **"E o Administrador?"** Tem mais liberdade: pode pesquisar quantas vezes quiser e definir a meta, hoje limitada a 100 pelo mesmo motivo. O que ele pesquisa passa a fazer parte da base.

## 6. Encaminhamentos

| # | Ação | Responsável | Prazo |
| --- | --- | --- | --- |
| 1 | Aprovar o PR da PO na `developer` | Renato | 28/11 |
| 2 | Concluir o deploy de banco, modelo e painel (#62) | Renato | 29/11 |
| 3 | Fazer o teste de usabilidade (#63) assim que o deploy sair | Renato | 29/11, no máximo 30/11 |
| 4 | Concluir a proteção das branches e a política de commits (#110) | Renato | 29/11 |
| 5 | Marcar e registrar a validação do dashboard (#32) | Hellen | 29/11 |
| 6 | Finalizar a sua parte da #86 e da #111; depois, ABNT e revisão final | Hellen | 29/11 |
| 7 | Concluir a sua parte da Visão e marcar a 2.5.2 na #86 | Gabriel | 28/11 |
| 8 | Concluir a sua parte da #86 | Julia | 28/11 |
| 9 | Verificar o suporte a GPU AMD (#102) com o Ricardo; se não resolver, registrar como débito técnico | Gabriel e Ricardo | 30/11 |
| 10 | Colocar no README os comandos de instalação do PyTorch para GPU | Gabriel e Ricardo | 29/11 |
| 11 | Repassar as pendências ao Ricardo (#86: Visão cap. 2 e Arquitetura 2.4; GPU; README) | Hellen | 29/11 |
| 12 | Alinhar com o Breno as partes dele na #110 (R-02 e R-07) e o saldo de créditos do XFetch | Hellen | 29/11 |
| 13 | Enviar a foto para o README e o site | Todos (Renato envia a dele) | 29/11 |
| 14 | Atualizar o site (MkDocs) com fotos e tecnologias da equipe | Hellen | 29/11 |
| 15 | Organizar a divisão e a ordem da apresentação e propor um horário de ensaio | Hellen | 29/11 |
| 16 | Ensaiar a apresentação (online) | Todos | 30/11 e 01/12 |

## 7. Pendências não resolvidas

- **Ordem e divisão da apresentação:** a PO traz a proposta até 29/11.
- **Horário do ensaio** de 30/11 e 01/12: a combinar no grupo.
- **Saldo de créditos do XFetch:** a confirmar com o Breno.
- **Pendências do Ricardo:** sem retorno até o fim da reunião.

## 8. Estacionamento

- **Modo daltônico** no painel: sugestão do Gabriel. Não entra no escopo desta entrega.
