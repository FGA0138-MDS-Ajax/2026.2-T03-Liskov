# Suíte de testes do SentIA

Este diretório contém os testes automatizados do projeto. A suíte cobre aquisição e importação de dados, pipeline e classificação, serviço HTTP, persistência MongoDB, pesquisa híbrida e interface Streamlit.

## 1. Configuração

Na raiz do repositório, instale as dependências de desenvolvimento:

```bash
uv sync --locked
```

A configuração do Pytest está em `pytest.ini`:

- `testpaths = tests`
- `pythonpath = .`
- `markers`: `unit`, `integration` e `component`

As fixtures compartilhadas ficam em `tests/conftest.py`; arquivos pequenos de entrada e casos controlados ficam em `tests/fixtures/`.

## 2. Níveis de teste (marcadores Pytest)

Os testes são classificados individualmente por nível por meio de marcadores `@pytest.mark.<nivel>`, refletindo o comportamento efetivamente verificado em cada caso de teste (e não apenas o nome do arquivo):

| Marcador | Significado | Exemplos de cobertura |
|---|---|---|
| `unit` | Testes de unidade: verificam funções, métodos, validações, regras de negócio e comportamentos isolados (usando dublês/mocks quando há dependências externas). | Normalização de rótulos, regras de busca textual, parser CSV, transformações do painel, regras de autenticação/sessão, cliente HTTP isolado. |
| `integration` | Testes de integração: verificam a interação entre módulos, serviços, rotas da API FastAPI (`TestClient`), repositórios ou persistência real em MongoDB. | Rotas `/analises`, `/analises/resumo`, `/analises/termos`, `/analises/evolucao`, administração via API, persistência no MongoDB, pipeline integrado com aquisição/CSV/XFetch. |
| `component` | Testes de componentes da aplicação: verificam componentes visuais e fluxos da interface Streamlit via `streamlit.testing.v1.AppTest` e especificações de gráficos. | Renderização do dashboard, filtros de período/sentimento/assunto, busca pública no X, fluxos administrativos na UI. *(Não são classificados como E2E.)* |

Um mesmo teste pode receber **mais de um marcador** quando tecnicamente justificável — por exemplo, testes que exercitam a interface Streamlit (`streamlit.testing`) conectada à API FastAPI real e/ou MongoDB real recebem ambos `@pytest.mark.component` e `@pytest.mark.integration`.

## 3. Executar os testes

```bash
# Suíte completa
uv run pytest

# Suíte completa com relatório de cobertura
uv run pytest -ra --cov=src --cov-report=term-missing

# Somente testes de unidade
uv run pytest -m unit

# Somente testes de integração
uv run pytest -m integration

# Somente testes de componentes
uv run pytest -m component

# Verificar se existe algum teste sem classificação
uv run pytest -m "not unit and not integration and not component" --collect-only
```

Caso utilize uma instalação personalizada do PyTorch (ex.: GPU), use `uv run --no-sync pytest ...` para preservar o ambiente configurado.

Verificações equivalentes às principais etapas do workflow de CI:

```bash
uv run ruff check src/apresentacao tests/test_painel_*.py
uv run ruff check --isolated --select F,E9 .
uv lock --check
```

O atalho `make check` reúne as verificações disponíveis no `Makefile`.

## 4. Dependência de MongoDB

A CI da branch `developer` provisiona um serviço `mongo:7` e define `MONGODB_URI_TESTE`. Os testes de banco/repositório precisam de uma instância MongoDB acessível para reproduzir esse cenário.

Em execução local sem `MONGODB_URI_TESTE` ou sem MongoDB acessível, os testes que dependem do serviço podem ser ignorados (*skipped*), conforme as fixtures e condições da suíte. Portanto, não é correto descrever toda a suíte atual como 100% offline.

## 5. Organização por área

Os módulos permanecem diretamente em `tests/` para manter descoberta simples e preservar os imports/fixtures compartilhados. A categorização abaixo é temática (complementar aos marcadores de nível `unit`, `integration` e `component` definidos em `pytest.ini`):

| Área | Módulos de teste |
|---|---|
| Aquisição, importação e auditoria | `test_aquisicao.py`, `test_auditoria_datasets.py`, `test_csv_importer.py`, `test_importacao.py` |
| Classificação e pipeline | `test_analisar_em_lotes.py`, `test_avaliacao.py`, `test_classificacao.py`, `test_comparar_modelos.py`, `test_pipeline.py`, `test_experimentos_bpsad.py` |
| API e serviço | `test_api.py`, `test_api_administracao.py`, `test_consultas_api.py`, `test_integracao_conjunta.py` |
| Persistência e pesquisa | `test_database.py`, `test_repositorio.py`, `test_persistencia_leitura.py`, `test_pesquisa_hibrida.py` |
| Apresentação Streamlit | `test_painel_administracao.py`, `test_painel_arquitetura.py`, `test_painel_config.py`, `test_painel_filtros.py`, `test_painel_fonte_api.py`, `test_painel_fonte_mock.py`, `test_painel_transformacoes.py`, `test_painel_ui.py` |
| XFetch | `test_xfetch.py`, `test_xfetch_pipeline.py` |
| QA/regressão | `test_qa_t09_t10.py` |

## 6. Fixtures e dados de teste

- `conftest.py`: fixtures compartilhadas e configuração da suíte.
- `fixtures/bpsad_sample.csv`: amostra sintética/controlada para testes do adaptador BPSAD.
- `fixtures/dataset_invalido.csv`, `dataset_valido.csv` e `dataset_vazio.csv`: cenários de importação CSV.

Os datasets de teste não devem ser confundidos com os corpora versionados em `Datasets/`.

## 7. Observações de manutenção

- Não mover testes para `unitarios/`, `integracao/` e `sistema/` sem ajustar `pytest.ini`, imports, caminhos de fixtures, comandos do Makefile e workflow da CI.
- Não remover testes só por nomes parecidos; comparar cenários, asserts e cobertura antes de consolidar.
- Testes de inferência BERTweet e chamadas externas devem continuar controlados por dublês/mocks para não exigir download de pesos nem consumo de API paga na suíte padrão.
- Os resultados históricos registrados em `docs/qa/` estão vinculados ao commit/ambiente em que foram gerados. Sempre identificar o SHA ao citar contagens de testes e cobertura.
