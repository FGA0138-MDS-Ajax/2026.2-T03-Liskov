# SentIA — branch `docs`

Esta branch guarda o portal de documentação do SentIA (grupo Liskov, T03, MDS UnB/FGA 2026.2), publicado em:

**https://fga0138-mds-ajax.github.io/2026.2-T03-Liskov/**

O código do projeto está na branch `developer` (integração) e na `main` (versão de produção). A `gh-pages` guarda o site gerado e não deve ser editada à mão.

## Rodar localmente

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdocs serve
```

Antes de abrir um PR, rode `mkdocs build --strict`.

## Publicação

O workflow [`.github/workflows/pages.yml`](.github/workflows/pages.yml) publica o site a cada push na `docs` e confere a compilação nos PRs para a `docs`. O Pages do repositório deve estar configurado em **Settings → Pages → Deploy from a branch → `gh-pages` / `(root)`**.

O passo a passo para adicionar atas, fotos e métricas está em [`docs/instrucoes/portal.md`](docs/instrucoes/portal.md).
