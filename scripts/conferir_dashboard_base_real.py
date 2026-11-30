"""Conferência da #32 (T14 a T17) na base real: o dashboard contra uma contagem independente.

O painel roda no ``AppTest`` no modo ``api``; o HTTP vai para a API FastAPI real, que lê o
MongoDB configurado no ``.env`` (``MONGODB_URI``). Para cada combinação de assunto, período
e sentimento, o script compara o que o painel mostra com o que ele calcula sozinho, em
Python, a partir dos documentos crus do banco:

- total dos indicadores e distribuição por sentimento;
- soma da evolução no período (só textos com data);
- termos frequentes (a regra de tokenização é a documentada no ``CONTRATO-API.md``);
- estado vazio quando nada corresponde.

O assunto segue a regra de ``src/comum/busca_textual.py`` (``corresponde``), aplicada
texto a texto, e não a consulta do MongoDB. O script só lê o banco.

Uso: ``uv run python scripts/conferir_dashboard_base_real.py [assunto ...]``.
Sai com código 1 se houver alguma divergência.
"""

from __future__ import annotations

import sys
from collections import Counter
from datetime import UTC, date
from itertools import product
from pathlib import Path
from urllib.parse import urlsplit

DIRETORIO_RAIZ = Path(__file__).resolve().parents[1]
if str(DIRETORIO_RAIZ) not in sys.path:
    sys.path.insert(0, str(DIRETORIO_RAIZ))

import pytest
from fastapi.testclient import TestClient

from src.comum.busca_textual import contar_termos, corresponde
from src.dados.database import connect_to_mongodb
from src.dados.repositorio import MAXIMO_TEXTOS_TERMOS, obter_colecao
from src.servico.main import app as api
from tests.test_painel_ui import executar_app

ASSUNTOS_PADRAO = [
    "custo de vida",
    "aluguel",
    "salário",
    "trump",
    "masterchef",
    "gasolina",
    "Ônibus",
    "assunto inexistente xyz",
]
PERIODOS = [None, (date(2026, 1, 1), date(2026, 12, 31))]
ROTULOS = {"positivo": "Positivo", "neutro": "Neutro", "negativo": "Negativo"}
LIMITE_TERMOS = 8  # o que o painel pede (secoes/termos.py)


def _dia_utc(data):
    return (data if data.tzinfo else data.replace(tzinfo=UTC)).astimezone(UTC).date()


def _esperadas(documentos, assunto, periodo, sentimento):
    selecionados = []
    for doc in documentos:
        if sentimento and doc["sentimento"] != sentimento:
            continue
        if assunto and not corresponde(assunto, doc.get("texto_original") or ""):
            continue
        if periodo:
            publicacao = doc.get("data_publicacao")
            if not publicacao or not periodo[0] <= _dia_utc(publicacao) <= periodo[1]:
                continue
        selecionados.append(doc)
    return selecionados


def _tabela(app, coluna):
    return next((t.value for t in app.table if coluna in t.value.columns), None)


def _divergencias(app, esperadas, assunto) -> list[str]:
    if app.exception or app.error:
        return [f"erro na tela: {app.exception or [e.value for e in app.error]}"]
    if not esperadas:
        return ["deveria mostrar o estado vazio"] if app.metric else []

    problemas = []
    contagem = Counter(d["sentimento"] for d in esperadas)
    total = app.metric[0].value.replace(".", "") if app.metric else None
    if total != str(len(esperadas)):
        problemas.append(f"total: painel {total}, esperado {len(esperadas)}")
    distribuicao = _tabela(app, "Percentual")
    if distribuicao is None or [int(q) for q in distribuicao["Quantidade"]] != [
        contagem[s] for s in ROTULOS
    ]:
        problemas.append("distribuição por sentimento diverge")
    termos = _tabela(app, "Termo")
    obtidos = (
        list(zip(termos["Termo"], map(int, termos["Quantidade"]), strict=True))
        if termos is not None
        else []
    )
    recentes = [d.get("texto_original") or "" for d in esperadas[:MAXIMO_TEXTOS_TERMOS]]
    if obtidos != contar_termos(recentes, limite=LIMITE_TERMOS, assunto=assunto):
        problemas.append(f"termos divergem: {obtidos[:3]}")
    evolucao = _tabela(app, "Período")
    soma = (
        int(evolucao[list(ROTULOS.values())].to_numpy().sum())
        if evolucao is not None
        else 0
    )
    datadas = sum(1 for d in esperadas if d.get("data_publicacao"))
    if soma != datadas:
        problemas.append(f"evolução: painel {soma}, esperado {datadas}")
    return problemas


def main(assuntos: list[str]) -> int:
    cliente = TestClient(api)
    mongo = connect_to_mongodb()
    documentos = list(
        obter_colecao(mongo).find(
            {},
            {
                "_id": 0,
                "texto_original": 1,
                "sentimento": 1,
                "data_publicacao": 1,
                "data_processamento": 1,
            },
        )
    )
    # A mesma ordem pública da API: a análise mais recente primeiro.
    documentos.sort(key=lambda d: d["data_processamento"], reverse=True)
    com_data = sum(1 for d in documentos if d.get("data_publicacao"))
    print(f"Base: {len(documentos)} análises, {com_data} com data de publicação.")

    ambiente = pytest.MonkeyPatch()
    ambiente.setattr(
        "requests.Session.get",
        lambda self, url, params=None, timeout=None: cliente.get(
            urlsplit(url).path, params=params
        ),
    )
    combinacoes = list(product([None, *assuntos], PERIODOS, [None, *ROTULOS]))
    divergentes = 0
    try:
        for assunto, periodo, sentimento in combinacoes:
            app = executar_app(ambiente, fonte="api")
            app.text_input(key="filtro_assunto").set_value(assunto or "")
            app.date_input(key="filtro_inicio").set_value(
                periodo[0] if periodo else None
            )
            app.date_input(key="filtro_fim").set_value(periodo[1] if periodo else None)
            app.selectbox(key="filtro_sentimento").select(
                ROTULOS.get(sentimento, "Todos")
            )
            app.button(key="aplicar_filtros").click().run()

            esperadas = _esperadas(documentos, assunto, periodo, sentimento)
            problemas = _divergencias(app, esperadas, assunto)
            divergentes += bool(problemas)
            contagem = dict(Counter(d["sentimento"] for d in esperadas))
            rotulo = (
                f"{assunto or '(sem assunto)'} | {'2026' if periodo else '(sem período)'}"
                f" | {sentimento or 'todos'}"
            )
            estado = "DIVERGE" if problemas else "OK"
            print(
                f"{estado:7} {rotulo}: {len(esperadas)} {contagem} {'; '.join(problemas)}"
            )
    finally:
        ambiente.undo()
        mongo.close()

    print(f"\nCombinações: {len(combinacoes)}. Divergências: {divergentes}.")
    return 1 if divergentes else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ASSUNTOS_PADRAO))
