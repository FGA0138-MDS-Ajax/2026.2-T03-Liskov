# Guia de Versionamento - Métodos de Desenvolvimento de Software (MDS)

Este documento reúne os comandos práticos de Git e GitHub adotados pelo grupo.

!!! info "Fonte oficial de verdade (Política de Gestão de Configuração — R-03)"
    A **política oficial e unificada** de branches, commits, Pull Requests, revisões, proteções e exceções está formalizada em [`docs/gestao/GESTAO_CONFIGURACAO.md`](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/gestao/GESTAO_CONFIGURACAO.md) na branch `developer`. Em caso de dúvida ou atualização de regras, prevalece sempre o disposto no plano oficial de Gestão de Configuração.

---

## 1. Configuração Inicial e Clonagem

Antes de iniciar qualquer trabalho, configure seu ambiente local e baixe o repositório do projeto.

### Configurando Identidade no Git
```bash
git config --global user.name "Seu Nome"
git config --global user.email "seu-email@exemplo.com"
```

### Clonando o Repositório
Baixe o repositório oficial da disciplina para a sua máquina local e acesse a pasta do projeto:
```bash
git clone https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov
cd 2026.2-T03-Liskov
```

---

## 2. Padronização de Commits (Conventional Commits)

Utilizaremos o padrão **Conventional Commits** para manter o histórico de alterações legível e semântico. Cada commit deve ter um propósito claro e focado em uma única responsabilidade.

### Estrutura do Commit

Conforme a política unificada em [`GESTAO_CONFIGURACAO.md`](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/gestao/GESTAO_CONFIGURACAO.md), a mensagem do commit deve seguir a estrutura abaixo:

```text
<tipo>(<escopo-opcional>): <descrição breve no imperativo> (#<issue>)

[corpo opcional explicando o 'por que' e o 'como']
```

### Tipos Permitidos e Quando Utilizar

* **`feat:`** (Feature) Adição de uma nova funcionalidade ao sistema.
  * *Exemplo:* `feat(api): adiciona rota de resumo de analises (#23)`
* **`fix:`** (Bugfix) Correção de um erro ou comportamento inesperado.
  * *Exemplo:* `fix(api): corrige validacao de data sem fuso horario (#22)`
* **`refactor:`** (Refatoração) Alteração no código que não corrige um bug nem adiciona uma nova funcionalidade, mas melhora a estrutura ou legibilidade.
  * *Exemplo:* `refactor(dados): unifica persistencia de analises no repositorio`
* **`docs:`** (Documentação) Alterações exclusivas em arquivos de documentação (como o README.md e guias em `docs/`).
  * *Exemplo:* `docs(gc): atualiza politica unificada de branches e commits (#110)`
* **`test:`** (Testes) Adição ou correção de testes automatizados.
  * *Exemplo:* `test(qa): classifica testes automatizados por nivel (#112)`
* **`chore:`** (Tarefas de manutenção) Atualizações de ferramentas, dependências, deploy ou portal MkDocs que não alteram o código de negócio.
  * *Exemplo:* `chore(deploy): adiciona Dockerfile para hospedagem da API (#62)`
* **`ci:`** (Integração contínua) Alterações em workflows e automações de CI/CD em `.github/workflows/`.
  * *Exemplo:* `ci: adiciona verificacao de lockfile no workflow de testes`

### Boas Práticas para Commits

1. Mantenha os commits pequenos e focados.
2. Escreva a descrição sempre no tempo verbal **imperativo** (ex: "adiciona", "remove", "corrige").
3. Não utilize letras maiúsculas no início da descrição, a menos que seja um nome próprio, e não finalize com ponto.

---

## 3. Manipulação de Branches

O trabalho nunca deve ser feito diretamente nas branches protegidas (`main`, `developer` ou `docs`). Cada nova tarefa deve ser desenvolvida em uma branch separada e integrada via Pull Request (com CI verde e aprovação de pelo menos 1 revisor, conforme [`GESTAO_CONFIGURACAO.md`](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/gestao/GESTAO_CONFIGURACAO.md)).

### Como Nomear sua Branch

O nome da branch deve ser curto, descritivo e seguir os prefixos oficiais:

* **`feat/<escopo-ou-issue>`** — nova funcionalidade (ex.: `feat/issue-113-filtro-assunto`)
* **`fix/<escopo-ou-issue>`** — correção de defeito (ex.: `fix/compatibilidade-gpu-pytorch`)
* **`test/<escopo-ou-issue>`** — testes e validações QA (ex.: `test/issue-112-t05-marcadores`)
* **`chore/<escopo-ou-issue>`** — infraestrutura, manutenção, deploy e atualizações do portal MkDocs (ex.: `chore/docs-r03-politica-gc`)
* **`docs-<escopo-ou-issue>`** — documentação na branch `developer` (ex.: `docs-issue-62-walkthrough-deploy`)

!!! warning "Restrição técnica do Git: nunca use o prefixo `docs/...`"
    Como existe uma branch permanente chamada `docs` (`refs/heads/docs`), o Git impede a criação de branches com barra após `docs` (como `docs/algo`). Para branches documentais na `developer`, use hífen (`docs-...`) ou `chore/...`.

### Comandos Essenciais para Branches

**1. Listar branches existentes (locais e remotas):**
```bash
git branch -a
```

**2. Atualizar as referências do repositório remoto:**
Antes de criar uma branch, garanta que você tem o estado mais recente do repositório.
```bash
git fetch
```

**3. Criar uma nova branch e mudar para ela simultaneamente:**
Certifique-se de estar partindo da branch correta (geralmente a `developer`) antes de executar este comando.
```bash
git checkout -b <nome-da-sua-branch>
```

**4. Mudar de uma branch para outra:**
```bash
git checkout <nome-da-branch-existente>
```

**5. Excluir uma branch localmente (após o código ser mergeado):**
```bash
git branch -d <nome-da-branch>
```

---

## 4. Fluxo de Trabalho (Garantindo que o commit vá para a branch certa)

Para evitar enviar código incompleto para a branch principal ou fazer commits no lugar errado, siga este fluxo de trabalho para toda nova alteração:

### Passo 1: Partindo da branch de desenvolvimento

Sempre inicie o trabalho a partir da branch de integração da equipe, que chamaremos de `developer`.

```bash
# Muda para a branch de integração
git checkout developer

# Atualiza a sua branch local com as últimas alterações do repositório remoto
git pull origin developer
```

### Passo 2: Criando sua branch de trabalho

Crie a branch específica para a sua tarefa.

```bash
git checkout -b feat/minha-nova-funcionalidade
```

### Passo 3: Realizando e "Commitando" as alterações

Faça as modificações necessárias no código. Após finalizar uma unidade lógica de trabalho:

```bash
# Verifica quais arquivos foram modificados
git status

# Adiciona os arquivos desejados para a área de stage (preparação para o commit)
git add <nome-do-arquivo>
# ou 'git add .' para adicionar todas as alterações do diretório atual

# Realiza o commit utilizando a padronização
git commit -m "feat: implementa envio de notificacao por email"
```

### Passo 4: Enviando a branch para o repositório remoto (GitHub)

Sua branch e seus commits só existem localmente. Para enviá-los para o GitHub:

```bash
# O '-u' (upstream) vincula sua branch local à branch remota
git push -u origin feat/minha-nova-funcionalidade
```

### Passo 5: Criando o Pull Request (PR)

Após o `push`, acesse o repositório no GitHub. Você verá um botão sugerindo a criação de um **Pull Request**.

1. Ao criar o PR, **certifique-se** de que a branch base (destino) seja a `developer` (para código e documentação técnica) ou `docs` (para o portal MkDocs), e não a `main`.
2. A interface mostrará algo como: `base: developer` <- `compare: feat/minha-nova-funcionalidade`.
3. Preencha integralmente o [template de Pull Request](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/.github/PULL_REQUEST_TEMPLATE.md) (incluindo a seção **Evidência de Falha** em PRs corretivos `fix`) e adicione revisores.

Apenas após a aprovação da CI (job `test`, quando aplicável) e aprovação de pelo menos um integrante diferente do autor (Code Review), o código será mesclado (merged).

---

**Resumo de Ouro:** Nunca faça commits diretos nas branches `main`, `developer` ou `docs`. Consulte sempre [`docs/gestao/GESTAO_CONFIGURACAO.md`](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/blob/developer/docs/gestao/GESTAO_CONFIGURACAO.md) como referência oficial de Gestão de Configuração.
