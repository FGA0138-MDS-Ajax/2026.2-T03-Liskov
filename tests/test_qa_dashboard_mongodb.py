"""QA da #32 (T14, T15, T16 e T17): o dashboard integrado, de ponta a ponta.

O painel roda no ``AppTest`` no modo ``api``; as chamadas HTTP vão para a API FastAPI real
(``TestClient``), que consulta um MongoDB real com uma base conhecida de 12 análises. Nada
é simulado entre o painel e o banco. Cada tela é comparada com um oráculo calculado no
próprio teste a partir da base e das regras documentadas:

- **T14 (RF13), dashboard:** indicadores, "Última análise" e listagem;
- **T15 (RF14), gráficos:** distribuição (rosca e tabela) e evolução no período;
- **T16 (RF15), resumo:** texto, distribuição e selo do predominante;
- **T17 (RF16), termos frequentes** (a #30, entregue em barras): só os textos do filtro;
- consistência entre as seções em 24 combinações de assunto, período e sentimento, e ao
  alternar os filtros numa mesma sessão;
- estados vazio, banco indisponível (503) e API fora do ar.

A responsividade (T18) não é verificável pelo ``AppTest``; ela tem evidência própria em
``docs/frontend/evidencias/t18-2026-11-27-temas/`` (64 de 64 capturas, PR #125).

Requer MongoDB (``MONGODB_URI_TESTE``); sem ele, o módulo é pulado localmente e falha no
CI, como os demais testes de persistência.
"""

import os
import re
from datetime import UTC, date, datetime, timedelta
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
import requests
from fastapi.testclient import TestClient
from pymongo.errors import ServerSelectionTimeoutError

from src.comum.busca_textual import contar_termos
from src.dados.database import (
    ErroConexaoMongoDB,
    connect_to_mongodb,
    disconnect_from_mongodb,
)
from src.dados.repositorio import criar_indices, obter_colecao, salvar_analise
from src.servico.dependencias import obter_colecao_analises
from src.servico.main import app as api
from tests.test_painel_ui import executar_app

PROCESSAMENTO_BASE = datetime(2026, 11, 28, 12, tzinfo=UTC)
ROTULO = {"positivo": "Positivo", "neutro": "Neutro", "negativo": "Negativo"}
ORDEM = ("positivo", "neutro", "negativo")
LIMITE_TERMOS = 8  # o que o painel pede (secoes/termos.py)

# (id_origem, fonte, sentimento, data_publicacao ou None, texto, assuntos de propósito)
# Os assuntos são escritos à mão, de propósito, para o oráculo não reusar a regra testada.
BASE_CONHECIDA = [
    ("a01", "X", "positivo", datetime(2026, 11, 2, 14, tzinfo=UTC),
     "O aluguel baixou e a feira ficou barata", {"aluguel"}),
    ("a02", "X", "negativo", datetime(2026, 11, 3, 9, tzinfo=UTC),
     "Aluguel subiu de novo, salário não acompanha", {"aluguel"}),
    ("a03", "csv", "negativo", datetime(2026, 11, 10, 18, tzinfo=UTC),
     "aluguel caro e salário curto", {"aluguel"}),
    ("a04", "csv", "neutro", datetime(2026, 11, 17, 11, tzinfo=UTC),
     "Reunião sobre aluguel social amanhã", {"aluguel"}),
    ("o01", "X", "negativo", datetime(2026, 10, 5, 7, tzinfo=UTC),
     "Ônibus lotado e atrasado hoje", {"ônibus"}),
    ("o02", "X", "negativo", datetime(2026, 10, 6, 8, tzinfo=UTC),
     "onibus atrasado de novo, passagem cara", {"ônibus"}),
    ("o03", "csv", "positivo", datetime(2026, 11, 20, 16, tzinfo=UTC),
     "ÔNIBUS novo chegou, passagem barata", {"ônibus"}),
    ("n01", "TweetSentBR", "positivo", None, "Adorei o programa de ontem", set()),
    ("n02", "TweetSentBR", "positivo", None, "programa ótimo, adorei", set()),
    ("n03", "TweetSentBR", "neutro", None, "programa começa às oito", set()),
    ("n04", "csv", "negativo", datetime(2026, 12, 1, 0, 30, tzinfo=UTC),
     "Feira cara, salário curto", set()),
    ("n05", "X", "positivo", datetime(2026, 11, 25, 21, tzinfo=UTC),
     "feira boa e barata @fulano https://exemplo.com", set()),
]  # fmt: skip
NOVEMBRO = (date(2026, 11, 1), date(2026, 11, 30))

COMBINACOES = [
    (None, None, None),
    (None, NOVEMBRO, "positivo"),
    ("aluguel", None, None),
    ("aluguel", NOVEMBRO, "negativo"),
    ("ônibus", None, "neutro"),
    ("ônibus", NOVEMBRO, None),
]


def _como_exibido(texto: str) -> str:
    """O painel não identifica autores: `@perfil` aparece como `@usuário` (decisão de 07/11)."""
    return re.sub(r"@\w+", "@usuário", texto)


def _minutos(indice: int) -> int:
    return indice + 1  # a01 é a mais recente; a ordem pública é a da base


def _oraculo(assunto=None, periodo=None, sentimento=None) -> list[tuple]:
    """Análises esperadas, na ordem pública (data de processamento decrescente)."""
    selecionadas = []
    for item in BASE_CONHECIDA:
        _, _, sent, publicacao, _, assuntos = item
        if assunto is not None and assunto not in assuntos:
            continue
        if sentimento is not None and sent != sentimento:
            continue
        if periodo is not None:
            if publicacao is None:
                continue
            if not periodo[0] <= publicacao.date() <= periodo[1]:
                continue
        selecionadas.append(item)
    return selecionadas


def _contagem(analises) -> dict[str, int]:
    return {s: sum(a[2] == s for a in analises) for s in ORDEM}


def _percentuais(contagem: dict[str, int]) -> dict[str, int]:
    """Maiores restos, como o painel: os percentuais inteiros somam 100."""
    total = sum(contagem.values())
    if not total:
        return dict.fromkeys(ORDEM, 0)
    brutos = {s: contagem[s] * 100 / total for s in ORDEM}
    inteiros = {s: int(brutos[s]) for s in ORDEM}
    sobra = 100 - sum(inteiros.values())
    for s in sorted(ORDEM, key=lambda s: brutos[s] - inteiros[s], reverse=True)[:sobra]:
        inteiros[s] += 1
    return inteiros


# ---------- fixtures: MongoDB real, API real e painel ligado à API ----------


@pytest.fixture(scope="module")
def cliente_mongodb():
    if os.getenv("SENTIA_TESTES_SEM_MONGODB") == "1":
        pytest.skip("MongoDB real desabilitado explicitamente nesta execução.")
    uri = os.getenv("MONGODB_URI_TESTE", "mongodb://127.0.0.1:27017")
    try:
        cliente = connect_to_mongodb(uri, timeout_ms=1000)
    except ErroConexaoMongoDB:
        if os.getenv("CI"):
            pytest.fail("MongoDB de teste indisponível no CI.")
        pytest.skip("MongoDB de teste indisponível (suba com docker/podman mongo:7).")
    yield cliente
    disconnect_from_mongodb(cliente)


@pytest.fixture(scope="module")
def colecao(cliente_mongodb):
    nome_banco = f"sentia_qa32_{uuid4().hex[:8]}"
    col = obter_colecao(cliente_mongodb, nome_banco)
    criar_indices(col)
    for indice, (id_origem, fonte, sentimento, publicacao, texto, _) in enumerate(
        BASE_CONHECIDA
    ):
        documento = {
            "id_origem": id_origem,
            "fonte": fonte,
            "texto_original": texto,
            "sentimento": sentimento,
            "modelo": {"nome": "modelo-qa"},
            "data_processamento": PROCESSAMENTO_BASE
            - timedelta(minutes=_minutos(indice)),
        }
        if publicacao is not None:
            documento["data_publicacao"] = publicacao
        assert salvar_analise(col, documento)
    yield col
    cliente_mongodb.drop_database(nome_banco)


@pytest.fixture(scope="module")
def cliente(colecao):
    def colecao_de_teste():
        yield colecao

    api.dependency_overrides[obter_colecao_analises] = colecao_de_teste
    try:
        yield TestClient(api)
    finally:
        api.dependency_overrides.pop(obter_colecao_analises, None)


@pytest.fixture
def painel(cliente, monkeypatch):
    """Abre o painel no modo ``api``, com o HTTP indo para a API FastAPI real."""

    def via_api_real(self, url, params=None, timeout=None):
        return cliente.get(urlsplit(url).path, params=params)

    monkeypatch.setattr("requests.Session.get", via_api_real)

    def abrir():
        app = executar_app(monkeypatch, fonte="api")
        assert not app.exception, app.exception
        return app

    return abrir


def _aplicar(app, assunto=None, periodo=None, sentimento=None):
    app.text_input(key="filtro_assunto").set_value(assunto or "")
    app.date_input(key="filtro_inicio").set_value(periodo[0] if periodo else None)
    app.date_input(key="filtro_fim").set_value(periodo[1] if periodo else None)
    app.selectbox(key="filtro_sentimento").select(ROTULO.get(sentimento, "Todos"))
    app.button(key="aplicar_filtros").click().run()
    assert not app.exception, app.exception
    return app


def _tabela(app, coluna):
    tabelas = [t.value for t in app.table if coluna in t.value.columns]
    return tabelas[0] if tabelas else None


def _resumo_textual(app) -> str:
    textos = [
        m.value
        for m in app.markdown
        if m.value.startswith(("Total de", "Nenhuma análise encontrada"))
    ]
    assert len(textos) == 1, textos
    return textos[0]


def _conferir_tela(app, assunto, periodo, sentimento):
    """Todas as seções do dashboard contra o oráculo e entre si."""
    esperadas = _oraculo(assunto, periodo, sentimento)
    contagem = _contagem(esperadas)
    total = len(esperadas)

    if total == 0:
        # Estado vazio: nenhum indicador, gráfico, termo ou tabela com dados.
        assert not app.metric and not app.dataframe
        assert any("Nenhum" in i.value for i in app.info)
        assert _resumo_textual(app).startswith("Nenhuma análise encontrada")
        return

    # T14: indicadores (total e percentual por sentimento) e listagem.
    percentuais = _percentuais(contagem)
    assert [m.value for m in app.metric] == [
        str(total),
        *(f"{percentuais[s]}%" for s in ORDEM),
    ]
    detalhes = [c.value for c in app.caption if c.value.endswith("texto(s)")]
    assert detalhes == [f"{contagem[s]} texto(s)" for s in ORDEM]
    listagem = app.dataframe[0].value
    assert list(listagem["Texto"]) == [_como_exibido(a[4]) for a in esperadas]
    assert list(listagem["Sentimento"]) == [ROTULO[a[2]] for a in esperadas]
    assert any(f"de {total} análises." in c.value for c in app.caption)

    # T15: distribuição (mesmos números dos indicadores) e evolução no período.
    distribuicao = _tabela(app, "Percentual")
    assert list(distribuicao["Sentimento"]) == [ROTULO[s] for s in ORDEM]
    assert [int(q) for q in distribuicao["Quantidade"]] == [contagem[s] for s in ORDEM]
    assert list(distribuicao["Percentual"]) == [f"{percentuais[s]}%" for s in ORDEM]
    datadas = [a for a in esperadas if a[3] is not None]
    evolucao = _tabela(app, "Período")
    if datadas:
        por_sentimento = {s: int(evolucao[ROTULO[s]].sum()) for s in ORDEM}
        assert por_sentimento == _contagem(datadas)
    else:
        assert evolucao is None
        assert any("Nenhum texto com data" in i.value for i in app.info)
    # A legenda conta os textos sem data do assunto e do sentimento, com ou sem período:
    # são os que nunca entram no gráfico (D-04), os mesmos do aviso do topo.
    sem_data = sum(a[3] is None for a in _oraculo(assunto, None, sentimento))
    avisos_sem_data = [
        c.value for c in app.caption if "sem data de publicação" in c.value
    ]
    assert avisos_sem_data == (
        [f"{sem_data} texto(s) sem data de publicação ficaram fora do gráfico."]
        if sem_data
        else []
    )

    # T16: resumo textual com os mesmos números.
    resumo = _resumo_textual(app)
    plural = "análise" if total == 1 else "análises"
    assert resumo.startswith(f"Total de {total} {plural}")
    assert (
        ", ".join(f"{ROTULO[s]} {contagem[s]} ({percentuais[s]}%)" for s in ORDEM)
        in resumo
    )

    # T17: termos frequentes só dos textos do filtro, sem as palavras do assunto.
    termos = _tabela(app, "Termo")
    esperado = contar_termos(
        [a[4] for a in esperadas], limite=LIMITE_TERMOS, assunto=assunto
    )
    if esperado:
        assert list(zip(termos["Termo"], (int(q) for q in termos["Quantidade"]))) == (
            esperado
        )
    else:
        assert termos is None


# ---------- T14 a T17 em todas as combinações ----------


@pytest.mark.component
@pytest.mark.integration
@pytest.mark.parametrize(
    ("assunto", "periodo", "sentimento"),
    COMBINACOES,
    ids=[
        f"{a or 'sem-assunto'}-{'novembro' if p else 'sem-periodo'}-{s or 'todos'}"
        for a, p, s in COMBINACOES
    ],
)
def test_t14_a_t17_dashboard_bate_com_a_base_em_cada_combinacao(
    painel, assunto, periodo, sentimento
):
    app = _aplicar(painel(), assunto, periodo, sentimento)

    assert not app.error
    _conferir_tela(app, assunto, periodo, sentimento)


# ---------- T14: dashboard ----------


@pytest.mark.component
@pytest.mark.integration
def test_t14_abre_com_toda_a_base_e_a_ultima_analise_real(painel):
    app = painel()

    assert not app.error
    _conferir_tela(app, None, None, None)
    mais_recente = PROCESSAMENTO_BASE - timedelta(minutes=_minutos(0))
    assert f"Última análise: {mais_recente:%d/%m/%Y %H:%M} (UTC)" in [
        c.value for c in app.caption
    ]
    # Sem filtro de período, nenhum texto fica de fora por falta de data (D-04).
    assert not [i for i in app.info if "ficaram fora do filtro" in i.value]


@pytest.mark.component
@pytest.mark.integration
def test_t14_periodo_avisa_os_textos_sem_data_que_ficaram_de_fora(painel):
    app = _aplicar(painel(), periodo=NOVEMBRO)

    sem_data = sum(a[3] is None for a in BASE_CONHECIDA)
    assert (
        f"{sem_data} texto(s) sem data de publicação ficaram fora do filtro de período."
        in [i.value for i in app.info]
    )


# ---------- Consistência ao alternar as seleções numa mesma sessão ----------


@pytest.mark.component
@pytest.mark.integration
def test_filtros_alternados_na_mesma_sessao_continuam_consistentes(painel):
    app = painel()
    sequencia = [
        ("aluguel", None, None),
        ("aluguel", NOVEMBRO, "negativo"),
        ("ônibus", None, "negativo"),
        (None, NOVEMBRO, None),
        ("ÔNIBUS", None, None),  # maiúsculas e acento não mudam o resultado
    ]
    for assunto, periodo, sentimento in sequencia:
        _aplicar(app, assunto, periodo, sentimento)
        oraculo = assunto.lower() if assunto else None
        _conferir_tela(app, oraculo, periodo, sentimento)


@pytest.mark.component
@pytest.mark.integration
def test_remover_o_assunto_pela_etiqueta_mantem_os_outros_filtros(painel):
    app = _aplicar(painel(), "aluguel", NOVEMBRO, "negativo")
    _conferir_tela(app, "aluguel", NOVEMBRO, "negativo")

    app.button(key="remover_assunto").click().run()

    _conferir_tela(app, None, NOVEMBRO, "negativo")


@pytest.mark.component
@pytest.mark.integration
def test_limpar_volta_para_a_base_inteira(painel):
    app = _aplicar(painel(), "ônibus", NOVEMBRO, "positivo")

    app.button(key="limpar_filtros").click().run()

    _conferir_tela(app, None, None, None)


@pytest.mark.component
@pytest.mark.integration
def test_t15_evolucao_por_mes_tem_um_periodo_por_mes_com_texto(painel):
    app = painel()
    app.segmented_control(key="evolucao_granularidade").set_value("mes").run()

    evolucao = _tabela(app, "Período")
    meses = sorted({(a[3].year, a[3].month) for a in BASE_CONHECIDA if a[3]})
    assert list(evolucao["Período"]) == [f"01/{m:02d}/{a}" for a, m in meses]
    assert int(evolucao[["Positivo", "Neutro", "Negativo"]].to_numpy().sum()) == sum(
        a[3] is not None for a in BASE_CONHECIDA
    )


@pytest.mark.component
@pytest.mark.integration
def test_t16_selo_do_predominante_acompanha_o_filtro(painel):
    app = _aplicar(painel(), "ônibus")  # 2 negativos e 1 positivo

    selos = [m.value for m in app.markdown if "Predominante" in m.value]
    assert selos == [
        ":red-badge[:material/sentiment_dissatisfied: Predominante: Negativo]"
    ]


@pytest.mark.component
@pytest.mark.integration
def test_t17_termos_tiram_o_assunto_mencoes_e_links(painel):
    app = _aplicar(painel(), "aluguel")
    tabela = _tabela(app, "Termo")
    termos = dict(zip(tabela["Termo"], tabela["Quantidade"], strict=True))
    assert "aluguel" not in {t.lower() for t in termos}
    assert int(termos["salário"]) == 2

    app = _aplicar(app, None, None, "positivo")
    termos = set(_tabela(app, "Termo")["Termo"])
    assert not {"fulano", "https", "exemplo"} & termos


# ---------- Estados vazio, erro e API fora do ar ----------


@pytest.mark.component
@pytest.mark.integration
def test_estado_vazio_com_assunto_sem_textos(painel):
    app = _aplicar(painel(), "inexistentexyz")

    assert not app.error and not app.metric and not app.dataframe
    assert "Nenhum texto sobre “inexistentexyz” na base." in [i.value for i in app.info]


@pytest.mark.component
@pytest.mark.integration
def test_estado_vazio_com_assunto_e_outros_filtros(painel):
    app = _aplicar(painel(), "aluguel", None, "neutro")
    assert len(app.metric) == 4  # existe: a04

    app = _aplicar(app, "aluguel", (date(2026, 10, 1), date(2026, 10, 31)), "neutro")

    assert "Nenhum texto sobre “aluguel” na base com os outros filtros aplicados." in [
        i.value for i in app.info
    ]


class _ColecaoForaDoAr:
    """Coleção cujo servidor não responde: toda operação falha como no PyMongo."""

    def __getattr__(self, nome):
        def falhar(*args, **kwargs):
            raise ServerSelectionTimeoutError("servidor fora do ar (simulado no QA)")

        return falhar


@pytest.mark.component
@pytest.mark.integration
def test_banco_indisponivel_mostra_erro_claro_sem_quebrar(painel):
    def colecao_fora_do_ar():
        yield _ColecaoForaDoAr()

    anterior = api.dependency_overrides[obter_colecao_analises]
    api.dependency_overrides[obter_colecao_analises] = colecao_fora_do_ar
    try:
        app = painel()
    finally:
        api.dependency_overrides[obter_colecao_analises] = anterior

    assert [e.value for e in app.error] == [
        "A API está no ar, mas o banco de dados está indisponível."
    ]
    assert not app.metric and not app.dataframe


@pytest.mark.component
@pytest.mark.integration
def test_api_fora_do_ar_mostra_erro_claro_sem_quebrar(painel, monkeypatch):
    def sem_conexao(self, url, params=None, timeout=None):
        raise requests.ConnectionError("conexão recusada")

    monkeypatch.setattr("requests.Session.get", sem_conexao)
    app = executar_app(monkeypatch, fonte="api")

    assert not app.exception
    assert [e.value for e in app.error] == [
        "Não foi possível conectar à API. Verifique se ela está em execução."
    ]
    assert not app.metric and not app.dataframe
