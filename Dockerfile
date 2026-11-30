# syntax=docker/dockerfile:1

FROM python:3.11-slim

# Instala o gerenciador uv diretamente da imagem oficial
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NO_CACHE=1 \
    UV_PYTHON_DOWNLOADS=never \
    UV_PYTHON_PREFERENCE=only-system \
    HF_HOME=/tmp/huggingface \
    SENTIA_DISPOSITIVO=cpu

# Usuário não-root padrão recomendado pelo Hugging Face Spaces (UID 1000)
RUN useradd -m -u 1000 user

WORKDIR /app
RUN chown user:user /app

USER user

# Copia metadados primeiro para aproveitar cache de camadas do Docker
COPY --chown=user:user pyproject.toml uv.lock .python-version ./

# Cria o ambiente virtual, instala PyTorch CPU-only (evita baixar ~2.5 GB de CUDA)
# e instala as demais dependências (incluindo grupo ml) travadas no uv.lock
RUN uv venv /app/.venv \
    && uv pip install --python /app/.venv/bin/python \
        --index-url https://download.pytorch.org/whl/cpu \
        "torch>=2.2,<3" \
    && uv export --locked --no-dev --group ml --no-hashes --prune torch -o /tmp/requirements.txt \
    && uv pip install --python /app/.venv/bin/python --no-deps -r /tmp/requirements.txt \
    && rm -f /tmp/requirements.txt

# Copia o código-fonte da aplicação
COPY --chown=user:user src ./src

EXPOSE 7860

CMD ["uv", "run", "--no-sync", "uvicorn", "src.servico.main:app", "--host", "0.0.0.0", "--port", "7860"]
