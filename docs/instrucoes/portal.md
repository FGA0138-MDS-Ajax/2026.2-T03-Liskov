# Como editar este portal

O portal é gerado pelo [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) a partir dos arquivos Markdown da branch **`docs`**. Cada push na `docs` publica o site automaticamente em [fga0138-mds-ajax.github.io/2026.2-T03-Liskov](https://fga0138-mds-ajax.github.io/2026.2-T03-Liskov/).

## Rodar o portal na sua máquina

```bash
git switch docs
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdocs serve
```

Abra `http://127.0.0.1:8000/2026.2-T03-Liskov/`. O site recarrega sozinho a cada arquivo salvo. Antes de abrir o PR, rode `mkdocs build --strict`: ele falha se houver link quebrado ou página fora do menu.

## Onde fica cada coisa

| O quê | Arquivo |
|---|---|
| Menu e configuração | `mkdocs.yml` |
| Página inicial | `docs/index.md` |
| Atas | `docs/atas-reuniao/` |
| Métricas e gráficos | `docs/metricas/` |
| Equipe | `docs/equipe/index.md` |
| Cores e estilos | `docs/assets/stylesheets/extra.css` |
| PDFs dos documentos | `docs/documentos/` |

## Adicionar uma ata

1. Crie `docs/atas-reuniao/ata-reuniao-N.md` copiando a estrutura de uma ata anterior (informações gerais, objetivo, assuntos, decisões e encaminhamentos).
2. Acrescente uma linha na tabela de `docs/atas-reuniao/index.md`.
3. Acrescente a ata no menu, em `mkdocs.yml`, dentro de `Atas de reunião`:

    ```yaml
    - "Ata 05 · 30/11": atas-reuniao/ata-reuniao-5.md
    ```

## Trocar a foto de um integrante

As fotos vêm do GitHub (`https://github.com/<usuario>.png`). Para usar outra foto:

1. Salve a imagem quadrada em `docs/assets/equipe/<nome>.jpg`.
2. Em `docs/equipe/index.md`, troque o endereço da foto daquela pessoa por `../assets/equipe/<nome>.jpg`.

## Atualizar as métricas

Os números e gráficos vêm de `docs/metricas/` na branch `developer`. Quando eles mudarem lá, copie os SVGs novos de `docs/metricas/graficos/` para a mesma pasta na `docs` e atualize as tabelas de `docs/metricas/index.md`, inclusive a data do retrato.

## Publicação

O workflow `.github/workflows/pages.yml` roda `mkdocs gh-deploy` em todo push na `docs` e publica na branch `gh-pages`. Em PRs para a `docs`, ele só confere se o site compila. Não edite a `gh-pages` à mão: ela é sobrescrita a cada publicação.
