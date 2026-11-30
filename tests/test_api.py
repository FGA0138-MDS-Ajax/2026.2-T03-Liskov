from datetime import UTC, datetime, timedelta
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from pymongo.errors import BulkWriteError, OperationFailure

from src.dados.database import ErroConexaoMongoDB
from src.processamento.pipeline import ErroInferencia, PipelineClassificacao
from src.servico import dependencias
from src.servico.administracao import ContextoAdministracao, exigir_administrador, obter_contexto
from src.servico.autenticacao import (
    Autenticador,
    ConfiguracaoAdmin,
    GerenciadorSessoes,
    Sessao,
    gerar_hash_senha,
)
from src.servico.dependencias import obter_colecao_analises, obter_pipeline
from src.servico.main import app

client = TestClient(app)


def _sessao_teste() -> Sessao:
    return Sessao(
        usuario="admin-teste",
        expira_em=datetime.now(UTC) + timedelta(minutes=30),
    )


@pytest.mark.integration
def test_health():
    resposta = client.get("/health")
    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok"}


@pytest.mark.integration
def test_falha_de_inferencia_retorna_servico_indisponivel(monkeypatch):
    class PipelineComFalha:
        def processar_registros(self, registros):
            raise ErroInferencia("falha operacional")

    monkeypatch.setitem(app.dependency_overrides, exigir_administrador, _sessao_teste)
    monkeypatch.setitem(
        app.dependency_overrides,
        obter_pipeline,
        lambda: PipelineComFalha(),
    )
    monkeypatch.setitem(
        app.dependency_overrides,
        obter_colecao_analises,
        lambda: object(),
    )

    resposta = client.post(
        "/analises",
        json={
            "registros": [
                {
                    "id_origem": "1",
                    "fonte": "teste",
                    "texto_original": "Texto de teste",
                }
            ]
        },
    )

    assert resposta.status_code == 503
    assert resposta.json() == {
        "detail": "Serviço de classificação indisponível."
    }


SEGREDO = "mongodb://admin:SENHA_NAO_EXPOR@servidor/sentia"
REGISTRO = {"id_origem": "1", "fonte": "teste", "texto_original": "Ótimo serviço"}


@pytest.fixture
def recursos(monkeypatch):
    classificador = Mock(nome_modelo="classificador-teste")
    classificador.prever_com_probabilidades.return_value = [{
        "sentimento": "POS",
        "probabilidades": {"positivo": 0.8, "negativo": 0.1, "neutro": 0.1},
    }]
    pipeline = PipelineClassificacao(classificador=classificador)
    colecao = Mock()
    colecao.insert_many.return_value.inserted_ids = ["id-mongo"]
    monkeypatch.setitem(app.dependency_overrides, exigir_administrador, _sessao_teste)
    monkeypatch.setitem(app.dependency_overrides, obter_pipeline, lambda: pipeline)
    monkeypatch.setitem(app.dependency_overrides, obter_colecao_analises, lambda: colecao)
    return classificador, colecao


@pytest.mark.integration
def test_post_analises_classifica_e_persiste(recursos):
    classificador, colecao = recursos
    resposta = client.post("/analises", json={"registros": [REGISTRO]})
    assert resposta.status_code == 201
    assert resposta.json() == {"recebidos": 1, "inseridos": 1, "duplicados": 0}
    classificador.prever_com_probabilidades.assert_called_once_with(["Ótimo serviço"])
    documentos = colecao.insert_many.call_args.args[0]
    assert documentos[0]["sentimento"] == "positivo"
    assert documentos[0]["modelo"] == {"nome": "classificador-teste"}
    assert documentos[0]["data_processamento"].tzinfo is not None
    assert "data_publicacao" not in documentos[0]
    assert colecao.insert_many.call_args.kwargs == {"ordered": False}


@pytest.mark.integration
@pytest.mark.parametrize("registros", [[], [{}], [{**REGISTRO, "texto_original": " "}],
                                      [{**REGISTRO, "fonte": 123}],
                                      [{**REGISTRO, "campo_extra": True}]])
def test_post_analises_rejeita_entrada_pydantic_invalida(recursos, registros):
    classificador, colecao = recursos
    resposta = client.post("/analises", json={"registros": registros})
    assert resposta.status_code == 422
    classificador.prever_com_probabilidades.assert_not_called()
    colecao.insert_many.assert_not_called()


@pytest.mark.integration
def test_post_analises_rejeita_data_invalida_sem_gravar(recursos):
    _, colecao = recursos
    resposta = client.post("/analises", json={"registros": [
        {**REGISTRO, "data_publicacao": "data-invalida"}
    ]})
    assert resposta.status_code == 400
    colecao.insert_many.assert_not_called()


@pytest.mark.integration
def test_post_analises_conta_duplicata(recursos):
    _, colecao = recursos
    colecao.insert_many.side_effect = BulkWriteError({
        "nInserted": 0, "writeErrors": [{"code": 11000}],
    })
    resposta = client.post("/analises", json={"registros": [REGISTRO]})
    assert resposta.status_code == 201
    assert resposta.json() == {"recebidos": 1, "inseridos": 0, "duplicados": 1}


@pytest.mark.integration
@pytest.mark.parametrize("origem", ["banco", "classificador"])
def test_post_analises_sanitiza_falhas_operacionais(recursos, origem):
    classificador, colecao = recursos
    if origem == "banco":
        colecao.insert_many.side_effect = OperationFailure(SEGREDO)
    else:
        classificador.prever_com_probabilidades.side_effect = RuntimeError(SEGREDO)
    resposta = client.post("/analises", json={"registros": [REGISTRO]})
    assert resposta.status_code == 503
    assert "SENHA_NAO_EXPOR" not in resposta.text
    assert resposta.json()["detail"] == (
        "Banco de dados indisponível." if origem == "banco"
        else "Serviço de classificação indisponível."
    )


@pytest.mark.integration
@pytest.mark.parametrize("fase", ["conexao", "colecao", "indices", "encerramento"])
def test_dependencia_mongodb_sanitiza_falhas_e_fecha_cliente(monkeypatch, fase):
    mongo = Mock()
    conectar = Mock(return_value=mongo)
    fechar = Mock()
    colecao = Mock()
    colecao.insert_many.return_value.inserted_ids = ["id"]
    obter = Mock(return_value=colecao)
    indices = Mock()
    if fase == "conexao":
        conectar.side_effect = ErroConexaoMongoDB(SEGREDO)
    elif fase == "colecao":
        obter.side_effect = OperationFailure(SEGREDO)
    elif fase == "indices":
        indices.side_effect = OperationFailure(SEGREDO)
    else:
        fechar.side_effect = ErroConexaoMongoDB(SEGREDO)
    monkeypatch.setattr(dependencias, "connect_to_mongodb", conectar)
    monkeypatch.setattr(dependencias, "disconnect_from_mongodb", fechar)
    monkeypatch.setattr(dependencias, "obter_colecao", obter)
    monkeypatch.setattr(dependencias, "criar_indices", indices)
    pipeline = Mock()
    pipeline.processar_registros.return_value = [{
        **REGISTRO, "sentimento": "positivo", "modelo": {"nome": "teste"},
        "data_processamento": datetime.now(UTC),
    }]
    monkeypatch.setitem(app.dependency_overrides, exigir_administrador, _sessao_teste)
    monkeypatch.setitem(app.dependency_overrides, obter_pipeline, lambda: pipeline)
    resposta = TestClient(app, raise_server_exceptions=False).post(
        "/analises", json={"registros": [REGISTRO]}
    )
    assert resposta.status_code == 503
    assert resposta.json() == {"detail": "Banco de dados indisponível."}
    if fase == "conexao":
        fechar.assert_not_called()
    else:
        fechar.assert_called_once_with(mongo)


@pytest.mark.integration
def test_dependencia_classificador_sanitiza_falha_de_carregamento(monkeypatch):
    carregar = Mock(side_effect=RuntimeError(SEGREDO))
    monkeypatch.setattr(dependencias, "_carregar_pipeline", carregar)
    monkeypatch.setitem(app.dependency_overrides, exigir_administrador, _sessao_teste)
    resposta = client.post("/analises", json={"registros": [REGISTRO]})
    assert resposta.status_code == 503
    assert resposta.json() == {"detail": "Classificador indisponível."}


# ---------- R14: Autenticação e autorização obrigatórias em POST /analises ----------


@pytest.fixture
def contexto_admin_r14(monkeypatch):
    """Contexto administrativo isolado com hash scrypt real e espiões de pipeline/banco."""
    agora = [datetime(2026, 11, 30, 12, 0, tzinfo=UTC)]
    senha_teste = "senha-segura-r14-teste"
    config = ConfiguracaoAdmin(
        usuario="admin_r14",
        hash_senha=gerar_hash_senha(senha_teste),
        sessao_minutos=30,
    )
    sessoes = GerenciadorSessoes(relogio=lambda: agora[0])
    contexto = ContextoAdministracao(autenticador=Autenticador(config, sessoes=sessoes))

    classificador = Mock(nome_modelo="classificador-r14")
    classificador.prever_com_probabilidades.return_value = [{
        "sentimento": "POS",
        "probabilidades": {"positivo": 0.9, "negativo": 0.05, "neutro": 0.05},
    }]
    pipeline = PipelineClassificacao(classificador=classificador)
    colecao = Mock()
    colecao.insert_many.return_value.inserted_ids = ["id-r14"]

    provedor_pipeline = Mock(return_value=pipeline)
    provedor_colecao = Mock(return_value=colecao)

    monkeypatch.setitem(app.dependency_overrides, obter_contexto, lambda: contexto)
    monkeypatch.setitem(app.dependency_overrides, obter_pipeline, lambda: provedor_pipeline())
    monkeypatch.setitem(app.dependency_overrides, obter_colecao_analises, lambda: provedor_colecao())
    return {
        "usuario": "admin_r14",
        "senha": senha_teste,
        "agora": agora,
        "contexto": contexto,
        "classificador": classificador,
        "colecao": colecao,
        "provedor_pipeline": provedor_pipeline,
        "provedor_colecao": provedor_colecao,
    }


@pytest.mark.integration
@pytest.mark.parametrize(
    "cabecalhos",
    [
        {},
        {"Authorization": ""},
        {"Authorization": "Bearer "},
        {"Authorization": "Bearer token-invalido-inexistente"},
        {"Authorization": "Basic YWRtaW46c2VuaGE="},
    ],
)
def test_post_analises_rejeita_sem_credenciais_ou_com_credenciais_invalidas(
    contexto_admin_r14, cabecalhos
):
    resposta = client.post("/analises", json={"registros": [REGISTRO]}, headers=cabecalhos)

    assert resposta.status_code == 401
    assert resposta.headers.get("www-authenticate") == "Bearer"
    assert resposta.json() == {"mensagem": "Sessão inválida ou expirada."}
    contexto_admin_r14["provedor_pipeline"].assert_not_called()
    contexto_admin_r14["provedor_colecao"].assert_not_called()
    contexto_admin_r14["classificador"].prever_com_probabilidades.assert_not_called()
    contexto_admin_r14["colecao"].insert_many.assert_not_called()


@pytest.mark.integration
def test_post_analises_autenticado_executa_fluxo_e_revogacao_bloqueia_novamente(
    contexto_admin_r14,
):
    login = client.post(
        "/auth/login",
        json={"usuario": contexto_admin_r14["usuario"], "senha": contexto_admin_r14["senha"]},
    )
    assert login.status_code == 200
    token = login.json()["token"]
    cabecalhos = {"Authorization": f"Bearer {token}"}

    resposta = client.post("/analises", json={"registros": [REGISTRO]}, headers=cabecalhos)
    assert resposta.status_code == 201
    assert resposta.json() == {"recebidos": 1, "inseridos": 1, "duplicados": 0}
    contexto_admin_r14["classificador"].prever_com_probabilidades.assert_called_once_with(
        ["Ótimo serviço"]
    )
    contexto_admin_r14["colecao"].insert_many.assert_called_once()

    # Após logout, a mesma credencial perde autorização e não pode mais processar nem gravar.
    logout = client.post("/auth/logout", headers=cabecalhos)
    assert logout.status_code == 204

    apos_logout = client.post("/analises", json={"registros": [REGISTRO]}, headers=cabecalhos)
    assert apos_logout.status_code == 401
    assert contexto_admin_r14["classificador"].prever_com_probabilidades.call_count == 1
    assert contexto_admin_r14["colecao"].insert_many.call_count == 1


@pytest.mark.integration
def test_post_analises_rejeita_sessao_expirada_sem_processar(contexto_admin_r14):
    login = client.post(
        "/auth/login",
        json={"usuario": contexto_admin_r14["usuario"], "senha": contexto_admin_r14["senha"]},
    )
    assert login.status_code == 200
    token = login.json()["token"]
    # Avança o relógio além dos 30 minutos de validade da sessão.
    contexto_admin_r14["agora"][0] += timedelta(minutes=31)

    resposta = client.post(
        "/analises",
        json={"registros": [REGISTRO]},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resposta.status_code == 401
    assert resposta.headers.get("www-authenticate") == "Bearer"
    contexto_admin_r14["provedor_pipeline"].assert_not_called()
    contexto_admin_r14["provedor_colecao"].assert_not_called()
    contexto_admin_r14["colecao"].insert_many.assert_not_called()


@pytest.mark.integration
def test_post_analises_fail_closed_quando_configuracao_admin_ausente(monkeypatch):
    monkeypatch.delenv("SENTIA_ADMIN_USUARIO", raising=False)
    monkeypatch.delenv("SENTIA_ADMIN_SENHA_HASH", raising=False)
    contexto_sem_config = ContextoAdministracao.do_ambiente()
    assert not contexto_sem_config.autenticador.configurado
    provedor_pipeline = Mock()
    provedor_colecao = Mock()
    monkeypatch.setitem(app.dependency_overrides, obter_contexto, lambda: contexto_sem_config)
    monkeypatch.setitem(app.dependency_overrides, obter_pipeline, lambda: provedor_pipeline())
    monkeypatch.setitem(app.dependency_overrides, obter_colecao_analises, lambda: provedor_colecao())

    login = client.post("/auth/login", json={"usuario": "admin", "senha": "123"})
    assert login.status_code == 503

    resposta = client.post(
        "/analises",
        json={"registros": [REGISTRO]},
        headers={"Authorization": "Bearer qualquer-token"},
    )
    assert resposta.status_code == 401
    provedor_pipeline.assert_not_called()
    provedor_colecao.assert_not_called()
