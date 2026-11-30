from types import SimpleNamespace

import pytest

from src.processamento.classificacao import baseline
from src.processamento.classificacao.bertweet import ClassificadorBertweet
from src.processamento.classificacao.rotulos import normalizar_rotulo


class AnalisadorFalso:
    """Imita o analisador do pysentimiento sem baixar o modelo."""

    def predict(self, textos):
        saida = []
        for t in textos:
            if "bom" in t:
                saida.append(SimpleNamespace(output="POS", probas={"POS": 0.9, "NEG": 0.05, "NEU": 0.05}))
            elif "ruim" in t:
                saida.append(SimpleNamespace(output="NEG", probas={"POS": 0.05, "NEG": 0.9, "NEU": 0.05}))
            else:
                saida.append(SimpleNamespace(output="NEU", probas={"POS": 0.1, "NEG": 0.1, "NEU": 0.8}))
        return saida

#O objetivo dessa fixture é simular o download do Hugging Face
#enquanto rola os testes, sem ter que precisar baixar o modelo real
@pytest.fixture
def snapshot_bertweet(monkeypatch):
    import sys
    from unittest.mock import Mock

    snapshot = Mock(
        return_value="/cache/bertweet/snapshot-fixo"
    )

    monkeypatch.setitem(
        sys.modules,
        "huggingface_hub",
        SimpleNamespace(snapshot_download=snapshot),
    )

    return snapshot

@pytest.mark.unit
def test_normalizar_rotulo():
    assert normalizar_rotulo("POS") == "positivo"
    assert normalizar_rotulo("Negativo") == "negativo"
    with pytest.raises(ValueError):
        normalizar_rotulo("talvez")


@pytest.mark.unit
def test_bertweet_mapeia_rotulos_e_respeita_lotes():
    clf = ClassificadorBertweet(analisador=AnalisadorFalso(), tamanho_lote=2)
    textos = ["muito bom", "muito ruim", "ok", "bom demais", "ruim demais"]
    assert clf.prever(textos) == ["positivo", "negativo", "neutro", "positivo", "negativo"]
    r = clf.prever_com_probabilidades(["muito bom"])[0]
    assert set(r["probabilidades"]) == {"positivo", "negativo", "neutro"}


@pytest.mark.unit
def test_bertweet_aceita_texto_unico_e_lista_vazia():
    clf = ClassificadorBertweet(analisador=AnalisadorFalso())
    assert clf.prever("muito bom") == ["positivo"]
    assert clf.prever([]) == []


@pytest.mark.unit
@pytest.mark.parametrize("tamanho_lote", [0, -1])
def test_bertweet_rejeita_lote_invalido(tamanho_lote):
    with pytest.raises(ValueError, match="maior que zero"):
        ClassificadorBertweet(analisador=AnalisadorFalso(), tamanho_lote=tamanho_lote)


@pytest.mark.unit
@pytest.mark.parametrize("texto", ["", "   "])
def test_bertweet_rejeita_texto_vazio(texto):
    clf = ClassificadorBertweet(analisador=AnalisadorFalso())
    with pytest.raises(ValueError, match="não pode ser vazio"):
        clf.prever(texto)


@pytest.mark.unit
def test_bertweet_rejeita_entrada_que_nao_seja_texto():
    clf = ClassificadorBertweet(analisador=AnalisadorFalso())
    with pytest.raises(TypeError, match="deve ser uma string"):
        clf.prever(["texto", None])


@pytest.mark.unit
def test_baseline_treina_e_preve_somente_rotulos_validos(tmp_path):
    x = ["otimo produto", "adorei o produto", "pessimo produto", "odiei o produto", "produto comum", "produto normal"] * 3
    y = ["positivo", "positivo", "negativo", "negativo", "neutro", "neutro"] * 3
    modelo = baseline.criar_baseline().fit(x, y)
    pred = modelo.predict(["adorei", "pessimo"])
    assert set(pred) <= {"positivo", "negativo", "neutro"}
    baseline.salvar(modelo, tmp_path / "m.pkl")
    assert baseline.carregar(tmp_path / "m.pkl").predict(["otimo"]).shape == (1,)


@pytest.mark.unit
@pytest.mark.parametrize("entrada", [
    {},
    {"texto": "Adorei o atendimento!"},
])
def test_bertweet_rejeita_dicionarios_antes_da_inferencia(entrada):
    from unittest.mock import Mock

    # Permite verificar se o analisador chegou a ser chamado.
    analisador = Mock()
    classificador = ClassificadorBertweet(analisador=analisador)

    # Dicionários devem ser rejeitados, inclusive quando estão vazios.
    with pytest.raises(TypeError, match="dicionário"):
        classificador.prever(entrada)

    # A entrada inválida não deve chegar ao modelo.
    analisador.predict.assert_not_called()


@pytest.mark.unit
def test_bertweet_configura_modelo_e_tamanho_do_lote(monkeypatch, snapshot_bertweet):
    import sys
    from unittest.mock import Mock

    # Este teste verifica a criacao do analisador, nao a selecao de GPU.
    monkeypatch.setenv("SENTIA_DISPOSITIVO", "cpu")

    # Substitui o carregamento real pra não acabar baixando o modelo durante o teste
    criar_analisador = Mock(return_value=AnalisadorFalso())
    modulo_simulado = SimpleNamespace(create_analyzer=criar_analisador)
    monkeypatch.setitem(sys.modules, "pysentimiento", modulo_simulado)

    ClassificadorBertweet(tamanho_lote=7)

    # Confere os parâmetros enviados à biblioteca ao criar o analisador
    criar_analisador.assert_called_once_with(
        task="sentiment",
        lang="pt",
        model_name=snapshot_bertweet.return_value,
        batch_size=7,
    )
    # Nova verificação
    snapshot_bertweet.assert_called_once_with(
        repo_id="pysentimiento/bertweet-pt-sentiment",
        revision="726612815d49447cbfe3f55bbfc2993c1f5fad10",
        ignore_patterns=["pytorch_model.bin"],
    )

@pytest.mark.unit
@pytest.mark.parametrize("nome_modelo", ["", "   ", None, 123])
def test_bertweet_rejeita_nome_modelo_invalido(nome_modelo):
    with pytest.raises(ValueError, match="nome_modelo"):
        ClassificadorBertweet(
            analisador=AnalisadorFalso(),
            nome_modelo=nome_modelo,
        )


@pytest.mark.unit
def test_bertweet_usa_modelo_original_por_padrao(monkeypatch, snapshot_bertweet):
    import sys
    from unittest.mock import Mock

    monkeypatch.setenv("SENTIA_DISPOSITIVO", "cpu")
    criar_analisador = Mock(return_value=AnalisadorFalso())
    monkeypatch.setitem(
        sys.modules,
        "pysentimiento",
        SimpleNamespace(create_analyzer=criar_analisador),
    )

    clf = ClassificadorBertweet()

    assert clf.nome_modelo == "pysentimiento/bertweet-pt-sentiment"
    assert criar_analisador.call_args.kwargs["model_name"] == snapshot_bertweet.return_value
    snapshot_bertweet.assert_called_once()

@pytest.mark.unit
def test_bertweet_carrega_modelo_local_selecionado(monkeypatch, snapshot_bertweet):
    import sys
    from unittest.mock import Mock

    caminho_modelo = "/home/ricar/models/sentia/modelo-c"
    monkeypatch.setenv("SENTIA_DISPOSITIVO", "cpu")
    criar_analisador = Mock(return_value=AnalisadorFalso())
    monkeypatch.setitem(
        sys.modules,
        "pysentimiento",
        SimpleNamespace(create_analyzer=criar_analisador),
    )

    clf = ClassificadorBertweet(nome_modelo=caminho_modelo)

    assert clf.nome_modelo == caminho_modelo
    assert criar_analisador.call_args.kwargs["model_name"] == caminho_modelo
    snapshot_bertweet.assert_not_called()

@pytest.mark.unit
def test_bertweet_preserva_revisao_no_fallback_cpu(monkeypatch, snapshot_bertweet):
    import sys
    from unittest.mock import Mock

    monkeypatch.setenv("SENTIA_DISPOSITIVO", "cuda")
    monkeypatch.setenv("SENTIA_GPU_INDEX", "0")
    monkeypatch.delenv("CUDA_VISIBLE_DEVICES", raising=False)

    cuda_simulada = SimpleNamespace(
        is_initialized=lambda: False,
        is_available=lambda: True,
        device_count=lambda: 1,
        empty_cache=lambda: None,
    )

    monkeypatch.setitem(
        sys.modules,
        "torch",
        SimpleNamespace(cuda=cuda_simulada),
    )

    analisador_gpu = Mock()
    analisador_gpu.predict.side_effect = RuntimeError("CUDA out of memory")

    criar_analisador = Mock(
        side_effect=[analisador_gpu, AnalisadorFalso()]
    )

    monkeypatch.setitem(
        sys.modules,
        "pysentimiento",
        SimpleNamespace(create_analyzer=criar_analisador),
    )

    clf = ClassificadorBertweet()

    assert clf.prever("muito bom") == ["positivo"]
    assert snapshot_bertweet.call_count == 2

    for chamada in snapshot_bertweet.call_args_list:
        assert chamada.kwargs["revision"] == "726612815d49447cbfe3f55bbfc2993c1f5fad10"

@pytest.mark.unit
def test_bertweet_preserva_negacoes_antes_da_inferencia():
    from unittest.mock import Mock

    textos = [
        "n\u00e3o gostei do atendimento",
        "nunca mais compro nesse lugar",
        "n\u00e3o \u00e9 ruim, mas poderia melhorar",
    ]
    resultado = SimpleNamespace(
        output="NEG",
        probas={"POS": 0.05, "NEG": 0.9, "NEU": 0.05},
    )
    analisador = Mock()
    analisador.predict.return_value = [resultado] * len(textos)

    classificador = ClassificadorBertweet(analisador=analisador)
    classificador.prever(textos)

    analisador.predict.assert_called_once_with(textos)


@pytest.mark.unit
def test_bertweet_preserva_urls_mencoes_emojis_pontuacao_e_acentos():
    from unittest.mock import Mock

    textos = [
        "Adorei!!! https://exemplo.com",
        "@usuario, voc\u00ea N\u00c3O gostou? \U0001f621",
        "Que experi\u00eancia incr\u00edvel, p\u00e9ssima n\u00e3o foi! \U0001f60a",
    ]
    resultado = SimpleNamespace(
        output="POS",
        probas={"POS": 0.9, "NEG": 0.05, "NEU": 0.05},
    )
    analisador = Mock()
    analisador.predict.return_value = [resultado] * len(textos)

    classificador = ClassificadorBertweet(analisador=analisador)
    classificador.prever(textos)

    analisador.predict.assert_called_once_with(textos)
