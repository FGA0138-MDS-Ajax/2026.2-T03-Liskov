#Mede a meta de desempenho das consultas (#112, T-08): 95% das respostas em até 2 s.


import argparse
import json
import math
import os
import platform
import random
import socket
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path

import requests
from pymongo import MongoClient

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.dados.repositorio import (
    criar_indices,
    criar_indices_complementares,
    salvar_analises,
)

BANCO_MEDICAO = "sentia_desempenho"
META_SEGUNDOS = 2.0
META_PERCENTUAL = 95.0
SEMENTE = 42
DATA_REFERENCIA = datetime(2026, 11, 28, 12, 0, tzinfo=UTC)
MODELO = {"nome": "pysentimiento/bertweet-pt-sentiment"}

ASSUNTOS = [
    "vacina",
    "eleição",
    "futebol",
    "inflação",
    "enem",
    "transporte",
    "chuva",
    "celular",
]
FRASES = {
    "positivo": [
        "adorei a notícia sobre {a}, finalmente uma coisa boa",
        "muito bom ver que {a} está melhorando por aqui",
        "que alegria, {a} foi um sucesso hoje",
    ],
    "negativo": [
        "que absurdo isso de {a}, ninguém aguenta mais",
        "péssimo, {a} só piora a cada dia",
        "estou revoltado com {a}, que vergonha",
    ],
    "neutro": [
        "saiu uma reportagem sobre {a} hoje à tarde",
        "alguém sabe o horário da reunião sobre {a}?",
        "li um texto sobre {a} no jornal",
    ],
}
DISTRIBUICAO = [("positivo", 0.45), ("negativo", 0.30), ("neutro", 0.25)]

FILTROS = {
    "sem filtro": {},
    "período": {"inicio": "2026-10-30", "fim": "2026-11-28"},
    "sentimento": {"sentimento": "negativo"},
    "assunto": {"assunto": "vacina"},
    "combinado": {
        "assunto": "futebol",
        "sentimento": "positivo",
        "inicio": "2026-09-01",
        "fim": "2026-11-28",
    },
}
ROTAS = {
    "/analises": {"pagina": 1, "tamanho": 20},
    "/analises/resumo": {},
    "/analises/termos": {"limite": 10},
    "/analises/evolucao": {"granularidade": "semana"},
}


def gerar_documentos(quantidade, semente=SEMENTE):
    sorteio = random.Random(semente)
    sentimentos = [s for s, _ in DISTRIBUICAO]
    pesos = [p for _, p in DISTRIBUICAO]
    documentos = []
    for i in range(quantidade):
        sentimento = sorteio.choices(sentimentos, pesos)[0]
        assunto = sorteio.choice(ASSUNTOS)
        texto = sorteio.choice(FRASES[sentimento]).format(a=assunto) + f" #{i}"
        principal = sorteio.uniform(0.5, 0.95)
        resto = 1 - principal
        outros = [s for s in sentimentos if s != sentimento]
        documento = {
            "id_origem": f"desempenho-{i:06d}",
            "fonte": sorteio.choice(["csv", "xfetch"]),
            "texto_original": texto,
            "sentimento": sentimento,
            "probabilidades": {
                sentimento: principal,
                outros[0]: resto / 2,
                outros[1]: resto / 2,
            },
            "modelo": dict(MODELO),
            "data_processamento": DATA_REFERENCIA
            - timedelta(minutes=sorteio.randint(0, 60 * 24 * 30)),
        }
        if sorteio.random() >= 0.10:
            documento["data_publicacao"] = DATA_REFERENCIA - timedelta(
                days=sorteio.randint(0, 179), minutes=sorteio.randint(0, 1439)
            )
        documentos.append(documento)
    return documentos


def percentil(valores, p):
    if not valores:
        return None
    ordenados = sorted(valores)
    posicao = max(1, math.ceil(p / 100 * len(ordenados)))
    return ordenados[posicao - 1]


def resumir(medicoes):
    tempos = [m["segundos"] for m in medicoes]
    dentro = sum(
        1 for m in medicoes if m["status"] == 200 and m["segundos"] <= META_SEGUNDOS
    )
    total = len(medicoes)
    return {
        "requisicoes": total,
        "erros": sum(1 for m in medicoes if m["status"] != 200),
        "mediana_s": percentil(tempos, 50),
        "p95_s": percentil(tempos, 95),
        "maximo_s": max(tempos) if tempos else None,
        "percentual_ate_2s": round(100 * dentro / total, 2) if total else None,
    }


def preparar_base(uri, volume):
    cliente = MongoClient(uri, serverSelectionTimeoutMS=5000)
    cliente.admin.command("ping")
    cliente.drop_database(BANCO_MEDICAO)
    colecao = cliente[BANCO_MEDICAO]["analises"]
    criar_indices(colecao)
    criar_indices_complementares(colecao)
    documentos = gerar_documentos(volume)
    for inicio in range(0, len(documentos), 1000):
        salvar_analises(colecao, documentos[inicio : inicio + 1000])
    versao = cliente.server_info().get("version")
    total = colecao.count_documents({})
    cliente.close()
    return total, versao


def porta_livre():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def subir_api(uri, porta):
    ambiente = dict(os.environ)
    ambiente["MONGODB_URI"] = f"{uri.rstrip('/')}/{BANCO_MEDICAO}"
    processo = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "src.servico.main:app",
            "--port",
            str(porta),
            "--log-level",
            "warning",
        ],
        cwd=RAIZ,
        env=ambiente,
    )
    url = f"http://127.0.0.1:{porta}"
    for _ in range(60):
        try:
            if requests.get(f"{url}/health", timeout=1).status_code == 200:
                return processo, url
        except requests.RequestException:
            pass
        if processo.poll() is not None:
            break
        time.sleep(0.5)
    processo.terminate()
    raise SystemExit(
        "A API não subiu. Confira se as dependências estão instaladas (uv sync)."
    )


def visitas():
    return [
        (rota, nome, {**FILTROS[nome], **extra})
        for nome in FILTROS
        for rota, extra in ROTAS.items()
    ]


def medir(url, sessao, rota, nome_filtro, parametros, usuario):
    inicio = time.perf_counter()
    try:
        status = sessao.get(f"{url}{rota}", params=parametros, timeout=30).status_code
    except requests.RequestException:
        status = 0
    return {
        "usuario": usuario,
        "rota": rota,
        "filtro": nome_filtro,
        "status": status,
        "segundos": round(time.perf_counter() - inicio, 4),
    }


def executar_carga(url, usuarios, rodadas):
    with requests.Session() as sessao:
        for rota, nome, parametros in visitas():
            medir(url, sessao, rota, nome, parametros, usuario=-1)

    medicoes = []
    trava = threading.Lock()

    def usuario(numero):
        sorteio = random.Random(SEMENTE + numero)
        with requests.Session() as sessao:
            for _ in range(rodadas):
                ordem = visitas()
                sorteio.shuffle(ordem)
                for rota, nome, parametros in ordem:
                    resultado = medir(url, sessao, rota, nome, parametros, numero)
                    with trava:
                        medicoes.append(resultado)

    inicio = time.perf_counter()
    with ThreadPoolExecutor(max_workers=usuarios) as executor:
        list(executor.map(usuario, range(usuarios)))
    return medicoes, round(time.perf_counter() - inicio, 2)


def commit_atual():
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=RAIZ,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def tabela_markdown(titulo, grupos):
    linhas = [
        f"| {titulo} | Requisições | Erros | Mediana (s) | p95 (s) | Máximo (s) | Até 2 s |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for nome, r in grupos.items():
        linhas.append(
            f"| {nome} | {r['requisicoes']} | {r['erros']} | {r['mediana_s']:.3f} | "
            f"{r['p95_s']:.3f} | {r['maximo_s']:.3f} | {r['percentual_ate_2s']:.2f}% |"
        )
    return "\n".join(linhas)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--uri",
        default="mongodb://localhost:27017",
        help="MongoDB, sem o nome do banco",
    )
    parser.add_argument("--volume", type=int, default=10_000)
    parser.add_argument("--usuarios", type=int, default=10)
    parser.add_argument("--rodadas", type=int, default=10)
    parser.add_argument(
        "--saida", type=Path, help="pasta para resultados.json e resumo.md"
    )
    parser.add_argument("--manter-base", action="store_true")
    args = parser.parse_args()

    print(f"Preparando {args.volume} análises na base {BANCO_MEDICAO}...")
    total_base, versao_mongo = preparar_base(args.uri, args.volume)
    processo, url = subir_api(args.uri, porta_livre())
    try:
        print(
            f"Medindo: {args.usuarios} usuários × {args.rodadas} rodadas × {len(visitas())} consultas..."
        )
        medicoes, duracao = executar_carga(url, args.usuarios, args.rodadas)
    finally:
        processo.terminate()
        processo.wait(timeout=10)
        if not args.manter_base:
            MongoClient(args.uri).drop_database(BANCO_MEDICAO)

    geral = resumir(medicoes)
    por_rota = {
        rota: resumir([m for m in medicoes if m["rota"] == rota]) for rota in ROTAS
    }
    por_filtro = {
        nome: resumir([m for m in medicoes if m["filtro"] == nome]) for nome in FILTROS
    }
    atingiu = geral["percentual_ate_2s"] >= META_PERCENTUAL
    resultado = {
        "executado_em": datetime.now(UTC).isoformat(timespec="seconds"),
        "commit": commit_atual(),
        "ambiente": {
            "sistema": platform.platform(),
            "processador": platform.processor() or platform.machine(),
            "nucleos": os.cpu_count(),
            "python": platform.python_version(),
            "mongodb": versao_mongo,
            "api": "uvicorn local, 1 processo",
        },
        "protocolo": {
            "volume_analises": total_base,
            "usuarios_simultaneos": args.usuarios,
            "rodadas_por_usuario": args.rodadas,
            "consultas_por_rodada": len(visitas()),
            "meta": f"{META_PERCENTUAL:.0f}% das requisições com HTTP 200 em até {META_SEGUNDOS:.0f} s",
            "semente": SEMENTE,
        },
        "duracao_carga_s": duracao,
        "geral": geral,
        "por_rota": por_rota,
        "por_filtro": por_filtro,
        "meta_atingida": atingiu,
    }

    resumo = "\n\n".join(
        [
            (
                f"**Resultado: {'meta atingida' if atingiu else 'meta NÃO atingida'}** — "
                f"{geral['percentual_ate_2s']:.2f}% das {geral['requisicoes']} requisições em até 2 s "
                f"(p95 = {geral['p95_s']:.3f} s, {geral['erros']} erros)."
            ),
            tabela_markdown("Rota", por_rota),
            tabela_markdown("Filtro", por_filtro),
        ]
    )
    print("\n" + resumo)
    if args.saida:
        args.saida.mkdir(parents=True, exist_ok=True)
        (args.saida / "resultados.json").write_text(
            json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (args.saida / "resumo.md").write_text(resumo + "\n", encoding="utf-8")
        print(f"\nResultados gravados em {args.saida}")
    return 0 if atingiu else 1


if __name__ == "__main__":
    raise SystemExit(main())
