import pytest

from scripts.medir_desempenho_consultas import (
    FILTROS,
    ROTAS,
    gerar_documentos,
    percentil,
    resumir,
    visitas,
)
from src.dados.repositorio import validar_analise


@pytest.mark.unit
def test_documentos_gerados_seguem_o_esquema_da_colecao():
    documentos = gerar_documentos(500)

    for documento in documentos:
        validar_analise(documento)
    assert len({d["id_origem"] for d in documentos}) == 500


@pytest.mark.unit
def test_documentos_sao_iguais_com_a_mesma_semente():
    assert gerar_documentos(50) == gerar_documentos(50)


@pytest.mark.unit
def test_parte_dos_textos_fica_sem_data_de_publicacao():
    documentos = gerar_documentos(2000)
    sem_data = sum(1 for d in documentos if "data_publicacao" not in d)

    assert 0.05 < sem_data / len(documentos) < 0.15


@pytest.mark.unit
def test_percentil_usa_a_posicao_mais_proxima():
    valores = list(range(1, 101))

    assert percentil(valores, 95) == 95
    assert percentil(valores, 50) == 50
    assert percentil([], 95) is None


@pytest.mark.unit
def test_resumo_conta_erros_como_fora_da_meta():
    medicoes = [{"status": 200, "segundos": 0.1}] * 18 + [
        {"status": 200, "segundos": 2.5},
        {"status": 503, "segundos": 0.05},
    ]

    resumo = resumir(medicoes)

    assert resumo["requisicoes"] == 20
    assert resumo["erros"] == 1
    assert resumo["percentual_ate_2s"] == 90.0
    assert resumo["maximo_s"] == 2.5


@pytest.mark.unit
def test_cada_rodada_passa_por_todas_as_rotas_e_filtros():
    combinacoes = {(rota, filtro) for rota, filtro, _ in visitas()}

    assert len(combinacoes) == len(ROTAS) * len(FILTROS)
