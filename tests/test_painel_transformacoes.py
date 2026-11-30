"""Cálculos exibidos no painel (critério da issue #28: percentuais somam 100%)."""

from datetime import UTC, date, datetime

import pytest

from src.apresentacao.contrato import Analise, FiltrosAnalises, ResumoAnalises
from src.apresentacao.transformacoes import (
    COLUNAS_LISTAGEM,
    SEM_DATA,
    calcular_percentuais,
    descrever_intervalo,
    formatar_inteiro,
    limitar_pagina,
    montar_distribuicao,
    montar_linhas_listagem,
    montar_resumo_textual,
    total_de_paginas,
)


@pytest.mark.unit
@pytest.mark.parametrize(
    "contagens",
    [
        {"positivo": 1, "neutro": 1, "negativo": 1},
        {"positivo": 2, "neutro": 2, "negativo": 3},
        {"positivo": 8, "neutro": 4, "negativo": 5},
        {"positivo": 1, "neutro": 0, "negativo": 0},
        {"positivo": 1, "neutro": 998, "negativo": 1},
    ],
)
def test_percentuais_somam_exatamente_100(contagens):
    assert sum(calcular_percentuais(contagens).values()) == 100


@pytest.mark.unit
def test_percentuais_exatos_nao_sao_alterados():
    assert calcular_percentuais({"positivo": 50, "neutro": 30, "negativo": 20}) == {
        "positivo": 50,
        "neutro": 30,
        "negativo": 20,
    }


@pytest.mark.unit
def test_percentuais_sem_registros_sao_zero():
    assert calcular_percentuais({}) == {"positivo": 0, "neutro": 0, "negativo": 0}


@pytest.mark.unit
@pytest.mark.parametrize(
    ("valor", "esperado"), [(0, "0"), (999, "999"), (1568, "1.568"), (1234567, "1.234.567")]
)
def test_formatar_inteiro_no_padrao_brasileiro(valor, esperado):
    assert formatar_inteiro(valor) == esperado


# --- Listagem de análises (#27) ---------------------------------------------------

ROTULOS = {"positivo": "Positivo", "neutro": "Neutro", "negativo": "Negativo"}


def _analise(**campos) -> Analise:
    base = {
        "id_origem": "a1",
        "fonte": "teste",
        "texto_original": "Texto de exemplo.",
        "sentimento": "positivo",
        "modelo_nome": "modelo-teste",
        "data_processamento": datetime(2026, 11, 10, 14, 5, tzinfo=UTC),
        "data_publicacao": datetime(2026, 10, 3, 23, 59, tzinfo=UTC),
    }
    return Analise(**{**base, **campos})


@pytest.mark.unit
@pytest.mark.parametrize(
    ("total", "tamanho", "esperado"),
    [(0, 20, 1), (1, 20, 1), (20, 20, 1), (21, 20, 2), (1568, 20, 79), (-5, 20, 1)],
)
def test_total_de_paginas_nunca_e_menor_que_um(total, tamanho, esperado):
    assert total_de_paginas(total, tamanho) == esperado


@pytest.mark.unit
@pytest.mark.parametrize("tamanho", [0, -1])
def test_tamanho_de_pagina_invalido_e_recusado(tamanho):
    with pytest.raises(ValueError):
        total_de_paginas(10, tamanho)


@pytest.mark.unit
@pytest.mark.parametrize(
    ("pagina", "total", "esperado"),
    [(1, 50, 1), (3, 50, 3), (9, 50, 3), (0, 50, 1), (-2, 50, 1), (5, 0, 1)],
)
def test_pagina_fica_dentro_dos_limites(pagina, total, esperado):
    assert limitar_pagina(pagina, total, 20) == esperado


@pytest.mark.unit
def test_intervalo_descrito_no_padrao_brasileiro():
    assert descrever_intervalo(1, 20, 1568, 20) == "Exibindo 1 a 20 de 1.568 análises."
    assert descrever_intervalo(79, 20, 1568, 8) == "Exibindo 1.561 a 1.568 de 1.568 análises."


@pytest.mark.unit
def test_intervalo_sem_itens_nao_inventa_numeros():
    assert descrever_intervalo(1, 20, 0, 0) == "Nenhuma análise nesta página."
    assert descrever_intervalo(9, 20, 50, 0) == "Nenhuma análise nesta página."


@pytest.mark.unit
def test_linha_da_listagem_tem_as_colunas_previstas_e_formatos_brasileiros():
    (linha,) = montar_linhas_listagem([_analise()], ROTULOS)
    assert tuple(linha) == COLUNAS_LISTAGEM
    assert linha["Sentimento"] == "Positivo"
    assert linha["Publicado em (UTC)"] == "03/10/2026"
    assert linha["Processado em (UTC)"] == "10/11/2026 14:05"
    assert linha["Fonte"] == "teste"
    assert linha["Modelo"] == "modelo-teste"


@pytest.mark.unit
def test_data_de_publicacao_ausente_nunca_e_inventada():
    (linha,) = montar_linhas_listagem([_analise(data_publicacao=None)], ROTULOS)
    assert linha["Publicado em (UTC)"] == SEM_DATA


@pytest.mark.unit
def test_mencoes_sao_mascaradas_na_listagem():
    (linha,) = montar_linhas_listagem(
        [_analise(texto_original="@fulano concordo com @ciclana, ok? a@b.com")], ROTULOS
    )
    assert linha["Texto"] == "@usuário concordo com @usuário, ok? a@b.com"


@pytest.mark.unit
def test_lista_vazia_gera_zero_linhas():
    assert montar_linhas_listagem([], ROTULOS) == []


# --- Distribuição dos sentimentos (#28) --------------------------------------------


@pytest.mark.unit
def test_distribuicao_tem_todas_as_classes_na_ordem_fixa():
    resumo = ResumoAnalises(total=10, por_sentimento={"negativo": 6, "positivo": 3, "neutro": 1})
    linhas = montar_distribuicao(resumo, ROTULOS)
    assert [l["Sentimento"] for l in linhas] == ["Positivo", "Neutro", "Negativo"]
    assert [l["Quantidade"] for l in linhas] == [3, 1, 6]
    assert sum(l["Percentual"] for l in linhas) == 100


@pytest.mark.unit
def test_distribuicao_mostra_zero_em_vez_de_esconder_a_classe():
    resumo = ResumoAnalises(total=4, por_sentimento={"positivo": 4, "neutro": 0, "negativo": 0})
    linhas = montar_distribuicao(resumo, ROTULOS)
    assert [l["Quantidade"] for l in linhas] == [4, 0, 0]
    assert [l["Rótulo"] for l in linhas] == ["4 (100%)", "0 (0%)", "0 (0%)"]


@pytest.mark.unit
def test_distribuicao_usa_o_formato_brasileiro_nos_milhares():
    resumo = ResumoAnalises(total=1568, por_sentimento={"positivo": 1000, "neutro": 400, "negativo": 168})
    assert montar_distribuicao(resumo, ROTULOS)[0]["Rótulo"] == "1.000 (64%)"


@pytest.mark.unit
def test_distribuicao_com_classe_ausente_no_resumo_conta_zero():
    resumo = ResumoAnalises(total=2, por_sentimento={"positivo": 2})
    assert [l["Quantidade"] for l in montar_distribuicao(resumo, ROTULOS)] == [2, 0, 0]


# --- Resumo textual (#29) ----------------------------------------------------------

SEM_FILTROS = FiltrosAnalises()


def _resumo(positivo: int, neutro: int, negativo: int) -> ResumoAnalises:
    return ResumoAnalises(
        total=positivo + neutro + negativo,
        por_sentimento={"positivo": positivo, "neutro": neutro, "negativo": negativo},
    )


@pytest.mark.unit
def test_resumo_textual_informa_total_distribuicao_e_predominancia():
    texto = montar_resumo_textual(_resumo(8, 4, 5), SEM_FILTROS, ROTULOS)
    assert texto == (
        "Total de 17 análises, sem filtros. "
        "Distribuição: Positivo 8 (47%), Neutro 4 (24%), Negativo 5 (29%). "
        "Sentimento predominante: positivo, com 47% das análises."
    )


@pytest.mark.unit
def test_resumo_textual_usa_os_mesmos_percentuais_dos_indicadores():
    resumo = _resumo(2, 2, 3)
    percentuais = calcular_percentuais(resumo.por_sentimento)
    texto = montar_resumo_textual(resumo, SEM_FILTROS, ROTULOS)
    assert f"Negativo 3 ({percentuais['negativo']}%)" in texto
    assert f"{percentuais['negativo']}% das análises" in texto


@pytest.mark.unit
def test_resumo_textual_descreve_os_filtros_aplicados():
    filtros = FiltrosAnalises(inicio=date(2026, 10, 1), fim=date(2026, 10, 31))
    texto = montar_resumo_textual(_resumo(30, 10, 10), filtros, ROTULOS)
    assert "considerando os filtros: publicadas de 01/10/2026 a 31/10/2026." in texto
    assert "Total de 50 análises" in texto


@pytest.mark.unit
def test_resumo_textual_sem_registros_nao_afirma_sentimento_nem_numeros():
    texto = montar_resumo_textual(_resumo(0, 0, 0), SEM_FILTROS, ROTULOS)
    assert texto.startswith("Nenhuma análise encontrada.")
    assert "não há distribuição nem sentimento predominante" in texto
    assert "%" not in texto and "predominante:" not in texto


@pytest.mark.unit
def test_resumo_textual_sem_registros_cita_os_filtros():
    filtros = FiltrosAnalises(sentimento="negativo")
    texto = montar_resumo_textual(_resumo(0, 0, 0), filtros, ROTULOS)
    assert "com sentimento negativo" in texto


@pytest.mark.unit
def test_resumo_textual_empate_no_topo_nao_declara_predominancia():
    texto = montar_resumo_textual(_resumo(5, 5, 2), SEM_FILTROS, ROTULOS)
    assert "Empate entre positivo e neutro, com 5 análises cada" in texto
    assert "predominante:" not in texto


@pytest.mark.unit
def test_resumo_textual_empate_triplo():
    texto = montar_resumo_textual(_resumo(4, 4, 4), SEM_FILTROS, ROTULOS)
    assert "Empate entre positivo, neutro e negativo, com 4 análises cada" in texto


@pytest.mark.unit
def test_resumo_textual_com_filtro_de_sentimento_nao_compara_classes():
    filtros = FiltrosAnalises(sentimento="positivo")
    texto = montar_resumo_textual(_resumo(8, 0, 0), filtros, ROTULOS)
    assert "com sentimento positivo" in texto
    assert "predominante:" not in texto
    assert "só o sentimento positivo" in texto


@pytest.mark.unit
def test_resumo_textual_no_singular_e_com_base_pequena():
    texto = montar_resumo_textual(_resumo(1, 0, 0), SEM_FILTROS, ROTULOS)
    assert "Total de 1 análise, sem filtros." in texto
    assert "A base é pequena" in texto


@pytest.mark.unit
def test_resumo_textual_base_grande_nao_traz_o_aviso_de_base_pequena():
    assert "A base é pequena" not in montar_resumo_textual(_resumo(8, 4, 5), SEM_FILTROS, ROTULOS)


@pytest.mark.unit
def test_resumo_textual_usa_o_formato_brasileiro_nos_milhares():
    texto = montar_resumo_textual(_resumo(1500, 100, 30), SEM_FILTROS, ROTULOS)
    assert "Total de 1.630 análises" in texto
    assert "Positivo 1.500" in texto
