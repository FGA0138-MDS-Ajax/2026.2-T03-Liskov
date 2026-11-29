
"""Configura o PyTorch para o hardware disponível no SentIA."""

import argparse
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]


def obter_versao_torch():
    """Obtém a versão do PyTorch definida no uv.lock."""
    with (RAIZ / "uv.lock").open("rb") as arquivo:
        lock = tomllib.load(arquivo)

    for pacote in lock["package"]:
        if pacote["name"] == "torch":
            return pacote["version"]

    raise RuntimeError("PyTorch não encontrado no uv.lock.")


def instalar_pytorch(versao, backend, simular=False):
    """Instala o PyTorch no ambiente virtual atual."""
    comando = [
        "uv", "pip", "install",
        "--python", sys.executable,
        "--reinstall-package", "torch",
        f"torch=={versao}",
        f"--torch-backend={backend}",
    ]

    if simular:
        comando.append("--dry-run")

    print(f"\nConfigurando PyTorch {versao} ({backend})", flush=True)

    return subprocess.run(comando, cwd=RAIZ).returncode == 0


def main():
    parser = argparse.ArgumentParser(
        description="Configuração do PyTorch para o SentIA."
    )

    parser.add_argument(
        "--backend",
        default="auto",
        help="Backend do PyTorch. Padrão: auto.",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula a instalação sem modificar o ambiente.",
    )

    args = parser.parse_args()

    if not shutil.which("uv"):
        print("Erro: uv não encontrado.")
        return 1

    if sys.prefix == sys.base_prefix:
        print("Erro: execute dentro do ambiente virtual do projeto.")
        return 1

    versao = obter_versao_torch()

    sucesso = instalar_pytorch(
        versao, args.backend, args.dry_run
    )

    if not sucesso and args.backend == "auto":
        print("\nFalha na configuração automática.")
        print("Tentando a distribuição para CPU.")

        sucesso = instalar_pytorch(
            versao, "cpu", args.dry_run
        )

    if not sucesso:
        print("\nNão foi possível configurar o PyTorch.")
        return 1

    if args.dry_run:
        print("\nSimulação concluída.")
        return 0

    print("\nInstalação concluída.")
    print("Use uv run --no-sync para preservar o backend.")

    return subprocess.run(
        [
            sys.executable,
            str(RAIZ / "scripts" / "diagnosticar_gpu.py"),
        ],
        cwd=RAIZ,
    ).returncode


if __name__ == "__main__":
    sys.exit(main())
