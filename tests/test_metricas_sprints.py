"""Métricas de projeto por Sprint (#111, M-01): as regras de contagem por issue (D-14)."""

from datetime import date

import pytest

from scripts.metricas_sprints import (
    burndown,
    calcular,
    faixa_cumprimento,
    gerar,
    linhas_csv,
    variacao_vs_media,
)


def _issue(numero, milestone, estado="CLOSED", fechada="2026-11-14T15:00:00Z", **extra):
    return {
        "numero": numero,
        "titulo": f"issue {numero}",
        "estado": estado,
        "motivo": extra.get("motivo", "COMPLETED" if estado == "CLOSED" else None),
        "criada_em": extra.get("criada", "2026-11-01T12:00:00Z"),
        "fechada_em": fechada if estado == "CLOSED" else None,
        "milestone": milestone,
    }


def _marcado(milestone, quando):
    return {"evento": "milestoned", "milestone": milestone, "quando": quando}


RETRATO = {
    "coletado_em": "2026-11-29T15:00:00+00:00",
    "milestones": [
        {"titulo": "Sprint 5", "prazo": "2026-11-16T00:00:00Z", "criado_em": "x"},
        {"titulo": "Sprint 6", "prazo": "2026-11-23T00:00:00Z", "criado_em": "x"},
        {"titulo": "Sprint 7", "prazo": "2026-11-30T00:00:00Z", "criado_em": "x"},
    ],
    "issues": [
        _issue(1, "Sprint 5"),  # concluída no prazo
        _issue(2, "Sprint 5", fechada="2026-11-17T02:00:00Z"),  # 16/11, 23h em Brasília
        _issue(3, "Sprint 7", fechada="2026-11-26T12:00:00Z"),  # S5 → S6 → S7
        _issue(
            4, "Sprint 5", fechada="2026-11-10T12:00:00Z"
        ),  # planejada na S6, entregue na S5
        _issue(5, "Sprint 6", fechada="2026-11-25T12:00:00Z"),  # concluída com atraso
        _issue(6, "Sprint 6", motivo="NOT_PLANNED"),  # cancelada
        _issue(7, "Sprint 7", estado="OPEN"),
        _issue(8, None, estado="OPEN"),  # sem milestone (épico): fora da conta
    ],
    "eventos": {
        "3": [
            _marcado("Sprint 5", "2026-11-02T12:00:00Z"),
            _marcado("Sprint 6", "2026-11-17T12:00:00Z"),
            _marcado("Sprint 7", "2026-11-24T12:00:00Z"),
        ],
        "4": [
            _marcado("Sprint 6", "2026-11-02T12:00:00Z"),
            _marcado("Sprint 5", "2026-11-10T12:00:00Z"),
        ],
        "7": [_marcado("Sprint 7", "2026-11-26T12:00:00Z")],
    },
}


@pytest.fixture
def sprints():
    return {s.nome: s for s in calcular(RETRATO)}


@pytest.mark.unit
def test_concluidas_comprometidas_e_carry_over(sprints):
    s5, s6, s7 = sprints["Sprint 5"], sprints["Sprint 6"], sprints["Sprint 7"]

    assert s5.comprometidas == {1, 2, 3, 4}
    assert s5.concluidas == {1, 2, 4} and s5.carry_over_saida == {3}
    assert s6.comprometidas == {3, 4, 5, 6} and s6.antecipadas == {4}
    assert s6.carry_over_entrada == {3} and s6.carry_over_saida == {3}
    assert s6.concluidas == {5} and s6.canceladas == {6}
    assert s7.carry_over_entrada == {3} and s7.abertas == {7}


@pytest.mark.unit
def test_issue_sem_milestone_nao_entra_em_nenhuma_sprint(sprints):
    assert all(8 not in s.comprometidas for s in sprints.values())


@pytest.mark.unit
def test_prazo_e_contado_no_horario_de_brasilia(sprints):
    # Fechada às 23h de 16/11 em Brasília (02h de 17/11 em UTC): ainda no prazo.
    assert sprints["Sprint 5"].no_prazo == {1, 2, 4}
    assert sprints["Sprint 6"].no_prazo == set()


@pytest.mark.unit
def test_cumprimento_desconta_as_antecipadas(sprints):
    assert sprints["Sprint 5"].cumprimento == pytest.approx(75.0)  # 3 de 4
    assert sprints["Sprint 6"].cumprimento == pytest.approx(100 / 3)  # 1 de 3


@pytest.mark.unit
@pytest.mark.parametrize(
    ("percentual", "faixa"),
    [(100, "adequada"), (90, "adequada"), (89.9, "atenção"), (70, "atenção"),
     (69.9, "desvio"), (50, "desvio"), (49.9, "crítica"), (0, "crítica"), (None, "N/D")],
)  # fmt: skip
def test_faixas_de_cumprimento_sem_sobreposicao(percentual, faixa):
    assert faixa_cumprimento(percentual) == faixa


@pytest.mark.unit
def test_variacao_so_existe_com_tres_sprints_anteriores(sprints):
    lista = list(sprints.values())
    assert [variacao_vs_media(lista, i) for i in range(3)] == [None, None, None]


@pytest.mark.unit
def test_sprint_em_andamento_fica_parcial(sprints):
    linhas = linhas_csv(list(sprints.values()), date(2026, 11, 29))

    assert linhas[-1]["situacao"] == "parcial em 29/11"
    assert linhas[-1]["faixa_cumprimento"] == "parcial"
    assert linhas[0]["situacao"] == "encerrada"


@pytest.mark.unit
def test_marco_fechado_encerra_a_sprint_no_dia_do_prazo():
    retrato = {
        **RETRATO,
        "milestones": [
            {**m, "fechado_em": "2026-11-30T16:18:54Z"}
            if m["titulo"] == "Sprint 7"
            else m
            for m in RETRATO["milestones"]
        ],
    }
    linhas = linhas_csv(calcular(retrato), date(2026, 11, 30))

    assert linhas[-1]["situacao"] == "encerrada"
    assert linhas[-1]["faixa_cumprimento"] != "parcial"


@pytest.mark.unit
def test_burndown_conta_a_entrada_no_escopo_e_os_fechamentos():
    pontos = {
        dia: (escopo, abertas) for dia, escopo, abertas in burndown(RETRATO, "Sprint 7")
    }

    assert pontos[date(2026, 11, 24)] == (1, 1)  # a 3 entra na S7
    assert pontos[date(2026, 11, 26)] == (2, 1)  # a 7 entra e a 3 fecha
    assert pontos[date(2026, 11, 30)] == (2, 1)


@pytest.mark.unit
def test_gerar_escreve_csv_e_graficos(tmp_path):
    import json

    retrato = tmp_path / "retrato.json"
    retrato.write_text(json.dumps(RETRATO), "utf-8")

    escritos = gerar(retrato, tmp_path)

    nomes = {p.name for p in escritos}
    assert "velocidade_equipe.csv" in nomes and "issues_por_sprint.svg" in nomes
    cabecalho = (tmp_path / "velocidade_equipe.csv").read_text("utf-8").splitlines()[0]
    assert "ponto" not in cabecalho.lower() and "story" not in cabecalho.lower()


# ---------- M-02: defeitos e cobertura ----------

LOG_CI = """
src/servico/main.py      120     4    97%
TOTAL                   4074   306    92%
================ 1165 passed, 1 skipped, 10 warnings in 69.90s ================
"""


@pytest.mark.unit
def test_le_cobertura_e_contagens_do_log_da_ci():
    from scripts.metricas_sprints import ler_log_ci

    assert ler_log_ci(LOG_CI) == {
        "linhas": 4074,
        "linhas_sem_cobertura": 306,
        "cobertura_pct": 92,
        "aprovados": 1165,
        "falhas": 0,
        "pulados": 1,
    }
    assert ler_log_ci("sem cobertura")["cobertura_pct"] is None


@pytest.mark.unit
@pytest.mark.parametrize(
    ("titulo", "e_correcao"),
    [
        ("fix: corrigir importador", True),
        ("fix(ml): compatibilizar contrato", True),
        ("test: corrige expectativas T10", True),
        ("feat(painel): filtrar por assunto", False),
        ("docs: prefixo fixo no título", False),
        ("docs(gc): corrigir autoria do EX-05", False),
    ],
)
def test_reconhece_pr_de_correcao_pelo_titulo(titulo, e_correcao):
    from scripts.metricas_sprints import PADRAO_CORRECAO

    assert bool(PADRAO_CORRECAO.search(titulo)) is e_correcao


@pytest.mark.unit
def test_defeitos_por_janela_separam_revisao_e_integracao():
    from scripts.metricas_sprints import calcular_qualidade

    retrato = {
        **RETRATO,
        "prs_integrados": [
            # Janela da Sprint 6 (17 a 23/11, horário de Brasília).
            {"numero": 90, "titulo": "fix: a", "integrado_em": "2026-11-18T12:00:00Z",
             "base": "developer"},
            {"numero": 91, "titulo": "fix(x): b", "integrado_em": "2026-11-20T12:00:00Z",
             "base": "feat/tela"},
            {"numero": 92, "titulo": "feat: c", "integrado_em": "2026-11-21T12:00:00Z",
             "base": "developer"},
            # Registro de defeitos, mesmo sem "fix" no título.
            {"numero": 93, "titulo": "test: ajusta T10", "integrado_em": "2026-11-22T12:00:00Z",
             "base": "developer"},
            # 23/11 às 22h em Brasília: ainda na Sprint 6.
            {"numero": 94, "titulo": "fix: d", "integrado_em": "2026-11-24T01:00:00Z",
             "base": "developer"},
        ],
        "cobertura": [
            {"sprint": "Sprint 6", "quando": "2026-11-23T10:00:00Z", "cobertura_pct": 93,
             "linhas": 3434, "aprovados": 913, "pulados": 1, "falhas": 0,
             "sha": "f3e5715abc", "execucao": 1},
        ],
    }  # fmt: skip

    linhas = {
        linha["sprint"]: linha for linha in calcular_qualidade(retrato, registro={93})
    }

    s6 = linhas["Sprint 6"]
    assert s6["prs_de_correcao"] == "#90 #91 #93 #94"
    assert (s6["corrigidos_na_revisao"], s6["corrigidos_apos_integracao"]) == ("1", "3")
    assert s6["defeitos_por_issue"] == "4.00"  # 4 defeitos, 1 issue concluída
    assert (s6["cobertura_src_pct"], s6["sha_ci"]) == ("93", "f3e5715")
    assert linhas["Sprint 5"]["cobertura_src_pct"] == "N/D"


@pytest.mark.unit
def test_cobertura_de_log_expirado_vem_do_retrato_anterior(tmp_path):
    import json

    from scripts.metricas_sprints import cobertura_de_retrato_anterior

    item = {"sprint": "Sprint 6", "execucao": 41, "cobertura_pct": 92, "linhas": 4096}
    (tmp_path / "github-2026-11-29.json").write_text(json.dumps({"cobertura": [item]}))

    assert cobertura_de_retrato_anterior(41, tmp_path) == item
    assert cobertura_de_retrato_anterior(99, tmp_path) is None
