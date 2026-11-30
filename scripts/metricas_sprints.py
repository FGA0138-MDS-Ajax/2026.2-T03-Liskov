"""Métricas por Sprint (#111): issues (M-01) e defeitos e cobertura de testes (M-02).

A unidade é a **issue concluída por Sprint**, sem estimativa por pontos (decisão D-14). Os
dados vêm dos milestones do GitHub: cada issue tem o milestone final e o histórico de
eventos ``milestoned`` e ``demilestoned``. Os PRs ficam de fora, porque a contagem dos
milestones no GitHub soma issues e PRs.

Dois passos:

- ``coletar`` grava um retrato do GitHub em ``docs/metricas/dados/`` (precisa do ``gh``
  autenticado). O retrato fica versionado, e qualquer pessoa refaz as contas sem acesso ao
  GitHub;
- ``gerar`` lê o retrato e escreve ``docs/metricas/velocidade_equipe.csv``,
  ``docs/metricas/qualidade_por_sprint.csv`` e os gráficos em ``docs/metricas/graficos/``.
  Usa só a biblioteca padrão.

Uma Sprint fica "encerrada" quando o marco (milestone) dela está fechado no GitHub ou quando
o retrato é posterior ao prazo; antes disso, aparece como parcial.

M-02: um **defeito** é um PR de correção integrado (título com ``fix`` ou "corrige") ou um
item do registro ``docs/qa/inspecao/DEFEITOS_E_CORRECOES.md``. PR do tipo ``docs`` que
"corrige" texto não é defeito do produto e fica fora da conta. Ele é "corrigido na revisão"
quando o PR de correção mira a branch de outra funcionalidade (o defeito não chegou à
``developer``) e "corrigido após a integração" quando mira a ``developer`` ou a ``main``. A
**cobertura** é a da última CI verde da ``developer`` até o fim do prazo da Sprint.

Uso::

    uv run python scripts/metricas_sprints.py coletar
    uv run python scripts/metricas_sprints.py gerar docs/metricas/dados/github-2026-11-29.json

As regras de cálculo estão em ``docs/metricas/PLANO_GQM_VIGENTE.md`` (Q2.1 a Q2.3).
"""

from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DIR_METRICAS = RAIZ / "docs" / "metricas"
REPOSITORIO = "FGA0138-MDS-Ajax/2026.2-T03-Liskov"
BRASILIA = timezone(timedelta(hours=-3))
SPRINTS = [f"Sprint {n}" for n in range(1, 8)]
# Períodos da Visão v1.0.0 (Tabela 2.3.1), para o burndown diário. Nas Sprints 1 a 4, os
# milestones foram replanejados (a 1 e a 2 vencem juntas em 03/11; a 3 foi criada no dia do
# próprio prazo), e um burndown diário nesses períodos seria enganoso: fica N/D.
PERIODOS_BURNDOWN = {
    "Sprint 5": (date(2026, 11, 10), date(2026, 11, 16)),
    "Sprint 6": (date(2026, 11, 17), date(2026, 11, 23)),
    "Sprint 7": (date(2026, 11, 24), date(2026, 11, 30)),
}
MINIMO_SPRINTS_MEDIA = 3  # Sprints válidas anteriores antes de comparar com a média
COLUNAS = [
    "sprint",
    "prazo_milestone",
    "comprometidas",
    "antecipadas",
    "concluidas",
    "concluidas_no_prazo",
    "carry_over_saida",
    "carry_over_entrada",
    "abertas",
    "canceladas",
    "cumprimento_pct",
    "faixa_cumprimento",
    "pontualidade_pct",
    "variacao_vs_media_pct",
    "situacao",
    "issues_concluidas",
    "issues_carry_over_saida",
    "issues_abertas",
]


# ---------- coleta ----------


def _gh(*args: str) -> object:
    saida = subprocess.run(["gh", *args], check=True, capture_output=True, text=True)
    return json.loads(saida.stdout)


def _fim_do_prazo(prazo: str) -> datetime:
    """Fim do dia do prazo, no horário de Brasília, em UTC."""
    dia = date.fromisoformat(prazo[:10])
    return datetime.combine(dia + timedelta(days=1), datetime.min.time(), BRASILIA)


def _coletar_cobertura(milestones: list[dict]) -> list[dict]:
    """Cobertura e testes da última CI verde (push) da ``developer`` até cada prazo."""
    execucoes = _gh(
        "run", "list", "--repo", REPOSITORIO, "--workflow", "CI", "--branch", "developer",
        "--limit", "500", "--json", "databaseId,headSha,createdAt,conclusion,event",
    )  # fmt: skip
    verdes = sorted(
        (e for e in execucoes if e["conclusion"] == "success" and e["event"] == "push"),
        key=lambda e: e["createdAt"],
    )
    resultado = []
    for m in milestones:
        if not m["title"].startswith("Sprint ") or not m["due_on"]:
            continue
        corte = _fim_do_prazo(m["due_on"])
        anteriores = [e for e in verdes if _instante(e["createdAt"]) < corte]
        if not anteriores:
            continue
        execucao = anteriores[-1]
        processo = subprocess.run(
            ["gh", "run", "view", str(execucao["databaseId"]), "--repo", REPOSITORIO, "--log"],
            check=False, capture_output=True, text=True,
        )  # fmt: skip
        if processo.returncode != 0:
            # O GitHub apaga os logs antigos da CI; vale o valor já gravado num retrato.
            anterior = cobertura_de_retrato_anterior(execucao["databaseId"])
            if anterior is None:
                raise subprocess.CalledProcessError(
                    processo.returncode, processo.args, processo.stdout, processo.stderr
                )
            resultado.append({**anterior, "sprint": m["title"]})
            continue
        resultado.append(
            {"sprint": m["title"], "execucao": execucao["databaseId"],
             "sha": execucao["headSha"], "quando": execucao["createdAt"],
             **ler_log_ci(processo.stdout)}
        )  # fmt: skip
    return resultado


def cobertura_de_retrato_anterior(
    execucao: int, pasta: Path | None = None
) -> dict | None:
    """Cobertura de uma execução da CI já gravada no retrato mais recente que a tenha."""
    pasta = DIR_METRICAS / "dados" if pasta is None else pasta
    for arquivo in sorted(pasta.glob("github-*.json"), reverse=True):
        for item in json.loads(arquivo.read_text("utf-8")).get("cobertura", []):
            if item.get("execucao") == execucao:
                return item
    return None


def ler_log_ci(log: str) -> dict:
    """Extrai a cobertura de ``src`` (linha TOTAL do pytest-cov) e as contagens do pytest."""
    cobertura = re.findall(r"TOTAL\s+(\d+)\s+(\d+)\s+(\d+)%", log)
    resumo = re.findall(r"=+ (.*?(?:passed|failed).*?) in [\d.]+s", log)
    contagens = dict.fromkeys(("passed", "failed", "skipped"), 0)
    if resumo:
        for quantidade, tipo in re.findall(
            r"(\d+) (passed|failed|skipped)", resumo[-1]
        ):
            contagens[tipo] = int(quantidade)
    linhas, faltando, percentual = cobertura[-1] if cobertura else (None, None, None)
    return {
        "linhas": int(linhas) if linhas else None,
        "linhas_sem_cobertura": int(faltando) if faltando else None,
        "cobertura_pct": int(percentual) if percentual else None,
        "aprovados": contagens["passed"],
        "falhas": contagens["failed"],
        "pulados": contagens["skipped"],
    }


def coletar(destino: Path | None = None) -> Path:
    issues = _gh(
        "issue", "list", "--repo", REPOSITORIO, "--state", "all", "--limit", "500",
        "--json", "number,title,state,stateReason,createdAt,closedAt,milestone",
    )  # fmt: skip
    eventos = {}
    for issue in issues:
        brutos = _gh(
            "api", f"repos/{REPOSITORIO}/issues/{issue['number']}/events?per_page=100"
        )
        eventos[str(issue["number"])] = [
            {
                "evento": e["event"],
                "milestone": (e.get("milestone") or {}).get("title"),
                "quando": e["created_at"],
            }
            for e in brutos
            if e["event"] in {"milestoned", "demilestoned", "closed", "reopened"}
        ]
    milestones = _gh("api", f"repos/{REPOSITORIO}/milestones?state=all&per_page=50")
    prs = _gh(
        "pr", "list", "--repo", REPOSITORIO, "--state", "merged", "--limit", "500",
        "--json", "number,title,mergedAt,baseRefName",
    )  # fmt: skip
    cobertura = _coletar_cobertura(milestones)
    hoje = datetime.now(BRASILIA).date()
    retrato = {
        "repositorio": REPOSITORIO,
        "coletado_em": datetime.now(UTC).isoformat(timespec="seconds"),
        "issues": [
            {
                "numero": i["number"],
                "titulo": i["title"],
                "estado": i["state"],
                "motivo": i.get("stateReason"),
                "criada_em": i["createdAt"],
                "fechada_em": i["closedAt"],
                "milestone": (i.get("milestone") or {}).get("title"),
            }
            for i in issues
        ],
        "eventos": eventos,
        "milestones": [
            {
                "titulo": m["title"],
                "prazo": m["due_on"],
                "criado_em": m["created_at"],
                "fechado_em": m.get("closed_at"),
            }
            for m in milestones
        ],
        "prs_integrados": [
            {
                "numero": pr["number"],
                "titulo": pr["title"],
                "integrado_em": pr["mergedAt"],
                "base": pr["baseRefName"],
            }
            for pr in prs
        ],
        "cobertura": cobertura,
    }
    destino = destino or DIR_METRICAS / "dados" / f"github-{hoje.isoformat()}.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(
        json.dumps(retrato, ensure_ascii=False, indent=1) + "\n", "utf-8"
    )
    return destino


# ---------- cálculo ----------


def _instante(texto: str) -> datetime:
    return datetime.fromisoformat(texto)


def _dia_brasilia(texto: str) -> date:
    return _instante(texto).astimezone(BRASILIA).date()


@dataclass
class Sprint:
    nome: str
    prazo: date
    marco_fechado: bool = False
    comprometidas: set[int] = field(default_factory=set)
    antecipadas: set[int] = field(default_factory=set)
    carry_over_saida: set[int] = field(default_factory=set)
    carry_over_entrada: set[int] = field(default_factory=set)
    concluidas: set[int] = field(default_factory=set)
    no_prazo: set[int] = field(default_factory=set)
    abertas: set[int] = field(default_factory=set)
    canceladas: set[int] = field(default_factory=set)

    @property
    def base(self) -> int:
        """Comprometidas, menos as entregues antes e realocadas para uma Sprint anterior."""
        return len(self.comprometidas - self.antecipadas)

    def encerrada(self, data_retrato: date) -> bool:
        """Marco fechado no GitHub ou retrato posterior ao prazo."""
        return self.marco_fechado or data_retrato > self.prazo

    @property
    def cumprimento(self) -> float | None:
        return 100 * len(self.concluidas) / self.base if self.base else None

    @property
    def pontualidade(self) -> float | None:
        return (
            100 * len(self.no_prazo) / len(self.concluidas) if self.concluidas else None
        )


def faixa_cumprimento(percentual: float | None) -> str:
    """Faixas da Q2.3 do GQM: a intensidade da ação cresce com o desvio."""
    if percentual is None:
        return "N/D"
    if percentual >= 90:
        return "adequada"
    if percentual >= 70:
        return "atenção"
    if percentual >= 50:
        return "desvio"
    return "crítica"


def calcular(retrato: dict) -> list[Sprint]:
    prazos = {
        m["titulo"]: date.fromisoformat(m["prazo"][:10])
        for m in retrato["milestones"]
        if m["prazo"]
    }
    fechados = {m["titulo"] for m in retrato["milestones"] if m.get("fechado_em")}
    sprints = {
        nome: Sprint(nome, prazos[nome], marco_fechado=nome in fechados)
        for nome in SPRINTS
        if nome in prazos
    }
    ordem = {nome: indice for indice, nome in enumerate(SPRINTS)}

    for issue in retrato["issues"]:
        numero = issue["numero"]
        eventos = sorted(
            retrato["eventos"].get(str(numero), []), key=lambda e: e["quando"]
        )
        historico = [e["milestone"] for e in eventos if e["evento"] == "milestoned"]
        final = issue["milestone"]
        if final and (not historico or historico[-1] != final):
            historico.append(final)  # milestone definido sem evento registrado
        sequencia = [
            m for i, m in enumerate(historico) if i == 0 or historico[i - 1] != m
        ]
        sequencia = [m for m in sequencia if m in sprints]

        for posicao, nome in enumerate(sequencia):
            sprint = sprints[nome]
            sprint.comprometidas.add(numero)
            anterior = sequencia[posicao - 1] if posicao else None
            if anterior and ordem[anterior] < ordem[nome]:
                sprint.carry_over_entrada.add(numero)
            if nome != final and final in sprints:
                if ordem[final] > ordem[nome]:
                    sprint.carry_over_saida.add(numero)
                else:
                    sprint.antecipadas.add(numero)

        if final in sprints:
            sprint = sprints[final]
            if issue["estado"] == "OPEN":
                sprint.abertas.add(numero)
            elif issue.get("motivo") == "NOT_PLANNED":
                sprint.canceladas.add(numero)
            else:
                sprint.concluidas.add(numero)
                if _dia_brasilia(issue["fechada_em"]) <= sprint.prazo:
                    sprint.no_prazo.add(numero)
    return [sprints[nome] for nome in SPRINTS if nome in sprints]


def variacao_vs_media(sprints: list[Sprint], indice: int) -> float | None:
    """Variação das concluídas contra a média das Sprints anteriores válidas (Q2.1).

    Só existe com pelo menos ``MINIMO_SPRINTS_MEDIA`` Sprints anteriores encerradas e média
    maior que zero; antes disso, a média ainda não diz nada sobre estabilidade.
    """
    anteriores = [len(s.concluidas) for s in sprints[:indice]]
    if len(anteriores) < MINIMO_SPRINTS_MEDIA:
        return None
    media = sum(anteriores) / len(anteriores)
    if not media:
        return None
    return 100 * (len(sprints[indice].concluidas) - media) / media


def burndown(retrato: dict, nome: str) -> list[tuple[date, int, int]]:
    """Por dia: (dia, escopo da Sprint até o fim do dia, issues ainda abertas)."""
    inicio, fim = PERIODOS_BURNDOWN[nome]
    entrada: dict[int, date] = {}
    fechamento: dict[int, date] = {}
    for issue in retrato["issues"]:
        if issue["milestone"] != nome or issue.get("motivo") == "NOT_PLANNED":
            continue
        numero = issue["numero"]
        eventos = retrato["eventos"].get(str(numero), [])
        marcos = [
            _dia_brasilia(e["quando"])
            for e in eventos
            if e["evento"] == "milestoned" and e["milestone"] == nome
        ]
        entrada[numero] = min(marcos) if marcos else _dia_brasilia(issue["criada_em"])
        if issue["fechada_em"]:
            fechamento[numero] = _dia_brasilia(issue["fechada_em"])
    pontos = []
    dia = inicio
    while dia <= fim:
        escopo = [n for n, d in entrada.items() if d <= dia]
        abertas = [n for n in escopo if n not in fechamento or fechamento[n] > dia]
        pontos.append((dia, len(escopo), len(abertas)))
        dia += timedelta(days=1)
    return pontos


# ---------- saída ----------


def _formatar(valor: float | None) -> str:
    return "N/D" if valor is None else f"{valor:.1f}"


def linhas_csv(sprints: list[Sprint], data_retrato: date) -> list[dict[str, str]]:
    linhas = []
    for indice, s in enumerate(sprints):
        encerrada = s.encerrada(data_retrato)
        linhas.append(
            {
                "sprint": s.nome,
                "prazo_milestone": s.prazo.isoformat(),
                "comprometidas": str(len(s.comprometidas)),
                "antecipadas": str(len(s.antecipadas)),
                "concluidas": str(len(s.concluidas)),
                "concluidas_no_prazo": str(len(s.no_prazo)),
                "carry_over_saida": str(len(s.carry_over_saida)),
                "carry_over_entrada": str(len(s.carry_over_entrada)),
                "abertas": str(len(s.abertas)),
                "canceladas": str(len(s.canceladas)),
                "cumprimento_pct": _formatar(s.cumprimento),
                "faixa_cumprimento": faixa_cumprimento(s.cumprimento)
                if encerrada
                else "parcial",
                "pontualidade_pct": _formatar(s.pontualidade),
                "variacao_vs_media_pct": (
                    _formatar(variacao_vs_media(sprints, indice))
                    if encerrada
                    else "parcial"
                ),
                "situacao": "encerrada"
                if encerrada
                else f"parcial em {data_retrato:%d/%m}",
                "issues_concluidas": " ".join(f"#{n}" for n in sorted(s.concluidas)),
                "issues_carry_over_saida": " ".join(
                    f"#{n}" for n in sorted(s.carry_over_saida)
                ),
                "issues_abertas": " ".join(f"#{n}" for n in sorted(s.abertas)),
            }
        )
    return linhas


def _svg(largura: int, altura: int, corpo: list[str], titulo: str) -> str:
    return "\n".join(
        [
            (
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
                f'viewBox="0 0 {largura} {altura}" role="img" aria-label="{titulo}" '
                'font-family="sans-serif" font-size="12">'
            ),
            f"<title>{titulo}</title>",
            f'<rect width="{largura}" height="{altura}" fill="#ffffff"/>',
            *corpo,
            "</svg>",
            "",
        ]
    )


CORES = {"comprometidas": "#9AA5B1", "concluidas": "#2F6FB2", "carry": "#D97706"}


def grafico_issues(sprints: list[Sprint], data_retrato: date) -> str:
    """Barras agrupadas por Sprint: comprometidas, concluídas e carry-over de saída."""
    largura, altura, margem, base_y = 760, 360, 50, 290
    maximo = max(len(s.comprometidas) for s in sprints) or 1
    escala = (base_y - 50) / maximo
    grupo = (largura - 2 * margem) / len(sprints)
    corpo = [
        (
            f'<text x="{largura / 2}" y="24" text-anchor="middle" font-size="15" '
            'font-weight="bold">Issues por Sprint (sem pontos, D-14)</text>'
        ),
        (
            f'<line x1="{margem}" y1="{base_y}" x2="{largura - margem}" y2="{base_y}" '
            'stroke="#333"/>'
        ),
    ]
    for indice, s in enumerate(sprints):
        x0 = margem + indice * grupo + grupo * 0.12
        barra = grupo * 0.25
        series = [
            ("comprometidas", len(s.comprometidas)),
            ("concluidas", len(s.concluidas)),
            ("carry", len(s.carry_over_saida)),
        ]
        for posicao, (chave, valor) in enumerate(series):
            x = x0 + posicao * barra
            h = valor * escala
            corpo.append(
                f'<rect x="{x:.1f}" y="{base_y - h:.1f}" width="{barra - 2:.1f}" '
                f'height="{h:.1f}" fill="{CORES[chave]}"/>'
            )
            corpo.append(
                f'<text x="{x + barra / 2 - 1:.1f}" y="{base_y - h - 4:.1f}" '
                f'text-anchor="middle">{valor}</text>'
            )
        corpo.append(
            f'<text x="{x0 + 1.5 * barra:.1f}" y="{base_y + 18}" text-anchor="middle">'
            f"{s.nome.replace('Sprint ', 'S')}"
            f"{'' if s.encerrada(data_retrato) else ' (parcial)'}</text>"
        )
    legenda = [
        ("comprometidas", "Comprometidas"),
        ("concluidas", "Concluídas"),
        ("carry", "Carry-over para Sprint seguinte"),
    ]
    for posicao, (chave, rotulo) in enumerate(legenda):
        x = margem + posicao * 200
        corpo.append(
            f'<rect x="{x}" y="{altura - 34}" width="12" height="12" fill="{CORES[chave]}"/>'
        )
        corpo.append(f'<text x="{x + 18}" y="{altura - 24}">{rotulo}</text>')
    return _svg(
        largura,
        altura,
        corpo,
        "Issues comprometidas, concluídas e carry-over por Sprint",
    )


def grafico_burndown(nome: str, pontos: list[tuple[date, int, int]], hoje: date) -> str:
    """Issues restantes por dia, com a linha de escopo e a ideal (do escopo inicial a zero)."""
    largura, altura, margem, base_y, topo = 520, 320, 50, 250, 50
    maximo = max(p[1] for p in pontos) or 1
    passo = (largura - 2 * margem) / (len(pontos) - 1)

    def y(valor: float) -> float:
        return base_y - (base_y - topo) * valor / maximo

    def x(indice: int) -> float:
        return margem + indice * passo

    observados = [(i, p) for i, p in enumerate(pontos) if p[0] <= hoje]
    corpo = [
        (
            f'<text x="{largura / 2}" y="24" text-anchor="middle" font-size="15" '
            f'font-weight="bold">Burndown por issues: {nome}</text>'
        ),
        f'<line x1="{margem}" y1="{base_y}" x2="{largura - margem}" y2="{base_y}" stroke="#333"/>',
        (
            f'<line x1="{x(0):.1f}" y1="{y(pontos[0][1]):.1f}" x2="{x(len(pontos) - 1):.1f}" '
            f'y2="{y(0):.1f}" stroke="#9AA5B1" stroke-dasharray="5,4"/>'
        ),
    ]
    escopo = " ".join(f"{x(i):.1f},{y(p[1]):.1f}" for i, p in observados)
    restantes = " ".join(f"{x(i):.1f},{y(p[2]):.1f}" for i, p in observados)
    corpo.append(
        f'<polyline points="{escopo}" fill="none" stroke="#D97706" stroke-width="2"/>'
    )
    corpo.append(
        f'<polyline points="{restantes}" fill="none" stroke="#2F6FB2" stroke-width="2.5"/>'
    )
    for i, p in observados:
        corpo.append(
            f'<circle cx="{x(i):.1f}" cy="{y(p[2]):.1f}" r="3" fill="#2F6FB2"/>'
        )
        corpo.append(
            f'<text x="{x(i):.1f}" y="{y(p[2]) - 7:.1f}" text-anchor="middle">{p[2]}</text>'
        )
    for i, p in enumerate(pontos):
        corpo.append(
            f'<text x="{x(i):.1f}" y="{base_y + 18}" text-anchor="middle">{p[0]:%d/%m}</text>'
        )
    legenda = [
        ("#2F6FB2", "Issues abertas"),
        ("#D97706", "Escopo"),
        ("#9AA5B1", "Ideal"),
    ]
    for posicao, (cor, rotulo) in enumerate(legenda):
        xl = margem + posicao * 140
        corpo.append(
            f'<rect x="{xl}" y="{altura - 30}" width="12" height="12" fill="{cor}"/>'
        )
        corpo.append(f'<text x="{xl + 18}" y="{altura - 20}">{rotulo}</text>')
    return _svg(largura, altura, corpo, f"Burndown por issues da {nome}")


# ---------- M-02: defeitos e cobertura ----------

REGISTRO_DEFEITOS = RAIZ / "docs" / "qa" / "inspecao" / "DEFEITOS_E_CORRECOES.md"
PADRAO_CORRECAO = re.compile(
    r"^(fix\b|hotfix\b)|^(?!docs\b)\w+(\([^)]*\))?: corrig", re.IGNORECASE
)
BRANCHES_INTEGRACAO = {"developer", "main"}
COLUNAS_QUALIDADE = [
    "sprint",
    "janela_de_integracao",
    "defeitos",
    "corrigidos_na_revisao",
    "corrigidos_apos_integracao",
    "issues_concluidas",
    "defeitos_por_issue",
    "cobertura_src_pct",
    "linhas_src",
    "testes_aprovados",
    "testes_pulados",
    "testes_falhas",
    "sha_ci",
    "execucao_ci",
    "prs_de_correcao",
]


def prs_do_registro(caminho: Path = REGISTRO_DEFEITOS) -> set[int]:
    """PRs citados nos títulos ``## Dxx — ... (#NN/#MM)`` do registro de defeitos."""
    if not caminho.exists():
        return set()
    numeros = set()
    for linha in caminho.read_text("utf-8").splitlines():
        if re.match(r"## D\d+", linha):
            numeros |= {int(n) for n in re.findall(r"#(\d+)", linha)}
    return numeros


def janelas_das_sprints(retrato: dict) -> list[tuple[str, date | None, date]]:
    """Cada Sprint recebe as integrações feitas depois do prazo anterior e até o seu prazo.

    As Sprints 1 a 3 foram replanejadas para vencer em 02 e 03/11; as integrações até
    03/11 ficam juntas, na primeira janela, porque a data não permite separá-las.
    """
    prazos = sorted(
        (date.fromisoformat(m["prazo"][:10]), m["titulo"])
        for m in retrato["milestones"]
        if m["prazo"] and m["titulo"] in SPRINTS
    )
    janelas, anterior = [], None
    agrupadas = [t for d, t in prazos if d <= date(2026, 11, 3)]
    if agrupadas:
        fim = max(d for d, t in prazos if t in agrupadas)
        janelas.append((" + ".join(sorted(agrupadas)), None, fim))
        anterior = fim
    for prazo, titulo in prazos:
        if titulo in agrupadas:
            continue
        janelas.append((titulo, anterior, prazo))
        anterior = prazo
    return janelas


def calcular_qualidade(retrato: dict, registro: set[int] | None = None) -> list[dict]:
    registro = prs_do_registro() if registro is None else registro
    concluidas = {s.nome: len(s.concluidas) for s in calcular(retrato)}
    cobertura = {c["sprint"]: c for c in retrato.get("cobertura", [])}
    linhas = []
    for nome, inicio, fim in janelas_das_sprints(retrato):
        prs = [
            pr
            for pr in retrato.get("prs_integrados", [])
            if (inicio is None or _dia_brasilia(pr["integrado_em"]) > inicio)
            and _dia_brasilia(pr["integrado_em"]) <= fim
            and (PADRAO_CORRECAO.search(pr["titulo"]) or pr["numero"] in registro)
        ]
        na_revisao = [pr for pr in prs if pr["base"] not in BRANCHES_INTEGRACAO]
        sprints = nome.split(" + ")
        issues = sum(concluidas.get(s, 0) for s in sprints)
        # No grupo das Sprints 1 a 3, vale a CI do último prazo (a mais recente).
        ci = max(
            (cobertura[s] for s in sprints if s in cobertura),
            key=lambda c: c["quando"],
            default={},
        )
        linhas.append(
            {
                "sprint": nome,
                "janela_de_integracao": f"{inicio or '...'} a {fim}",
                "defeitos": str(len(prs)),
                "corrigidos_na_revisao": str(len(na_revisao)),
                "corrigidos_apos_integracao": str(len(prs) - len(na_revisao)),
                "issues_concluidas": str(issues),
                "defeitos_por_issue": f"{len(prs) / issues:.2f}" if issues else "N/D",
                "cobertura_src_pct": str(ci.get("cobertura_pct") or "N/D"),
                "linhas_src": str(ci.get("linhas") or "N/D"),
                "testes_aprovados": str(ci.get("aprovados", "N/D")),
                "testes_pulados": str(ci.get("pulados", "N/D")),
                "testes_falhas": str(ci.get("falhas", "N/D")),
                "sha_ci": (ci.get("sha") or "N/D")[:7],
                "execucao_ci": str(ci.get("execucao", "N/D")),
                "prs_de_correcao": " ".join(
                    f"#{n}" for n in sorted(pr["numero"] for pr in prs)
                ),
            }
        )
    return linhas


def gerar(caminho_retrato: Path, destino: Path = DIR_METRICAS) -> list[Path]:
    retrato = json.loads(caminho_retrato.read_text("utf-8"))
    data_retrato = _dia_brasilia(retrato["coletado_em"])
    sprints = calcular(retrato)
    escritos = []

    csv_saida = destino / "velocidade_equipe.csv"
    with csv_saida.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=COLUNAS, lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(linhas_csv(sprints, data_retrato))
    escritos.append(csv_saida)

    graficos = destino / "graficos"
    graficos.mkdir(parents=True, exist_ok=True)
    barras = graficos / "issues_por_sprint.svg"
    barras.write_text(grafico_issues(sprints, data_retrato), "utf-8")
    escritos.append(barras)
    for nome in PERIODOS_BURNDOWN:
        arquivo_svg = graficos / f"burndown_{nome.lower().replace(' ', '')}.svg"
        arquivo_svg.write_text(
            grafico_burndown(nome, burndown(retrato, nome), data_retrato), "utf-8"
        )
        escritos.append(arquivo_svg)

    if "prs_integrados" in retrato:
        qualidade = destino / "qualidade_por_sprint.csv"
        with qualidade.open("w", newline="", encoding="utf-8") as arquivo:
            escritor = csv.DictWriter(
                arquivo, fieldnames=COLUNAS_QUALIDADE, lineterminator="\n"
            )
            escritor.writeheader()
            escritor.writerows(calcular_qualidade(retrato))
        escritos.append(qualidade)
    return escritos


def main(argumentos: list[str]) -> int:
    if argumentos[:1] == ["coletar"]:
        print(coletar())
        return 0
    if argumentos[:1] == ["gerar"] and len(argumentos) == 2:
        for caminho in gerar(Path(argumentos[1])):
            print(caminho.relative_to(RAIZ))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
