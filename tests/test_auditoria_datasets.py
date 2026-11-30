"""Testes da auditoria reprodutível de datasets (Issues #3 e #4)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.processamento.aquisicao.auditoria_datasets import (
    auditar_dataset_csv,
    calcular_sha256_arquivo,
    detectar_codificacao_utf8,
    main,
)


@pytest.mark.unit
def test_auditoria_dataset_sintetico_metricas_e_hash(
    arquivo_csv_valido: Path,
) -> None:
    """Verifica as métricas da auditoria usando a fixture controlada do projeto."""
    relatorio = auditar_dataset_csv(arquivo_csv_valido)

    assert relatorio.nome_arquivo == "dataset_valido.csv"
    assert relatorio.sha256 == calcular_sha256_arquivo(arquivo_csv_valido)
    assert relatorio.tamanho_bytes == arquivo_csv_valido.stat().st_size
    assert relatorio.codificacao == "UTF-8"
    assert relatorio.colunas == ["id", "texto", "sentimento", "fonte", "data"]
    assert relatorio.possui_coluna_id_original is True
    assert relatorio.possui_coluna_data is True
    assert relatorio.possui_coluna_split is False

    assert relatorio.total_lidos == 5
    assert relatorio.total_importados == 5
    assert relatorio.total_descartados == 0
    assert relatorio.contagem_por_classe == {
        "POS": 2,
        "NEG": 2,
        "NEU": 1,
    }
    assert relatorio.proporcao_por_classe == {
        "POS": 40.0,
        "NEG": 40.0,
        "NEU": 20.0,
    }
    assert relatorio.datas_preenchidas == 4

    assert relatorio.duplicatas_exatas.textos_unicos == 5
    assert relatorio.duplicatas_exatas.grupos_duplicados == 0
    assert relatorio.duplicatas_exatas.ocorrencias_excedentes == 0
    assert relatorio.duplicatas_exatas.registros_envolvidos == 0
    assert relatorio.duplicatas_exatas.grupos_conflitantes == 0

    assert relatorio.duplicatas_normalizadas.textos_unicos == 5
    assert relatorio.duplicatas_normalizadas.grupos_duplicados == 0
    assert relatorio.duplicatas_normalizadas.ocorrencias_excedentes == 0
    assert relatorio.duplicatas_normalizadas.registros_envolvidos == 0
    assert relatorio.duplicatas_normalizadas.grupos_conflitantes == 0


@pytest.mark.unit
def test_auditoria_bpsad_sample_e_cli(
    arquivo_bpsad_sample: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verifica a auditoria sobre a amostra BPSAD e a saída JSON da CLI."""
    codigo = main([str(arquivo_bpsad_sample)])
    assert codigo == 0

    saida = capsys.readouterr().out
    dados = json.loads(saida)

    assert dados["nome_arquivo"] == "bpsad_sample.csv"
    assert dados["codificacao"] == "UTF-8"
    assert dados["possui_coluna_id_original"] is True
    assert dados["possui_coluna_data"] is True
    assert dados["total_lidos"] == 5
    assert dados["total_importados"] == 5
    assert dados["total_descartados"] == 0
    assert dados["datas_preenchidas"] == 5
    assert dados["contagem_por_classe"] == {"POS": 2, "NEU": 1, "NEG": 2}


@pytest.mark.unit
def test_auditoria_modo_sem_duplicatas_e_descartes_tolerantes(
    tmp_path: Path,
) -> None:
    """Verifica modo --sem-duplicatas e contabilização de descartes em arquivos grandes."""
    csv_misto = tmp_path / "bpsad_misto.csv"
    csv_misto.write_text(
        "review_text,rating,dataset\n"
        '"Produto excelente",5,b2w\n'
        '"",1,b2w\n'
        '"Produto ruim",1,buscape\n',
        encoding="utf-8",
    )

    relatorio = auditar_dataset_csv(csv_misto, rastrear_duplicatas=False)
    assert relatorio.total_lidos == 3
    assert relatorio.total_importados == 2
    assert relatorio.total_descartados == 1
    assert relatorio.descartes_por_motivo == {"texto_vazio": 1}
    assert relatorio.duplicatas_exatas.textos_unicos == 0
    assert calcular_sha256_arquivo(csv_misto) == relatorio.sha256
    assert detectar_codificacao_utf8(csv_misto) == "UTF-8"
