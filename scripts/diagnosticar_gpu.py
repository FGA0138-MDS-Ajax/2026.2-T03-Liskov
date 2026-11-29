
"""Diagnóstico dos dispositivos de inferência disponíveis no SentIA."""

import platform


def testar_dispositivo(torch, dispositivo):
    """Verifica se o dispositivo consegue executar operações reais."""
    try:
        tensor = torch.ones((2, 2), device=dispositivo)
        resultado = (tensor @ tensor).cpu()

        if not torch.isfinite(resultado).all().item():
            raise RuntimeError("Resultado não finito")

        print(f"  {dispositivo}: operacional")
        return True

    except (RuntimeError, AssertionError, NotImplementedError) as erro:
        print(f"  {dispositivo}: falha ({erro})")
        return False


def main():
    print("=== Diagnóstico de hardware - SentIA ===")
    print(f"Sistema: {platform.system()}")
    print(f"Arquitetura: {platform.machine()}")
    print(f"Python: {platform.python_version()}")

    try:
        import torch
    except ImportError:
        print("PyTorch não está instalado.")
        return

    print(f"PyTorch: {torch.__version__}")
    print(f"CUDA: {torch.version.cuda}")
    print(f"ROCm: {torch.version.hip}")

    cuda = torch.cuda.is_available()

    xpu = (
        hasattr(torch, "xpu")
        and torch.xpu.is_available()
    )

    mps = (
        hasattr(torch.backends, "mps")
        and torch.backends.mps.is_available()
    )

    print("\n=== Backends disponíveis ===")
    print(f"CUDA/ROCm: {cuda}")
    print(f"Intel XPU: {xpu}")
    print(f"Apple MPS: {mps}")

    print("\n=== Testes de execução ===")

    dispositivos = []

    if cuda:
        backend = "ROCm" if torch.version.hip else "CUDA"

        for indice in range(torch.cuda.device_count()):
            print(f"GPU {indice}: {torch.cuda.get_device_name(indice)}")
            print(f"Backend: {backend}")

            dispositivo = f"cuda:{indice}"

            if testar_dispositivo(torch, dispositivo):
                dispositivos.append(dispositivo)

    if xpu:
        for indice in range(torch.xpu.device_count()):
            dispositivo = f"xpu:{indice}"

            if testar_dispositivo(torch, dispositivo):
                dispositivos.append(dispositivo)

    if mps and testar_dispositivo(torch, "mps"):
        dispositivos.append("mps")

    if testar_dispositivo(torch, "cpu"):
        dispositivos.append("cpu")

    print("\n=== Resultado ===")
    print(f"Dispositivos operacionais: {', '.join(dispositivos)}")

    if dispositivos == ["cpu"]:
        print("Nenhuma GPU operacional detectada pelo PyTorch.")

    if dispositivos:
        print(f"Dispositivo sugerido: {dispositivos[0]}")
    else:
        print("Nenhum dispositivo operacional detectado.")


if __name__ == "__main__":
    main()
