# ── Etapa 1: builder ──────────────────────────────────────────
# instala as dependências numa imagem temporária
FROM python:3.12-slim AS builder

# instala o uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# copia os arquivos de dependências
COPY pyproject.toml uv.lock ./

# instala as dependências no diretório /app/.venv
RUN uv sync --frozen --no-dev

# ── Etapa 2: runtime ──────────────────────────────────────────
# imagem final — só o necessário para rodar
FROM python:3.12-slim AS runtime

# instala netcat para o script de espera do migrations
RUN apt-get update && apt-get install -y netcat-traditional curl && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# copia o ambiente virtual da etapa anterior
COPY --from=builder /app/.venv /app/.venv

# copia o código da aplicação
COPY app/ ./app/
COPY migrations/ ./migrations/
COPY alembic.ini ./

# garante que o Python usa o venv instalado
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH="/app"

# porta que a API vai expor
EXPOSE 8000

# comando padrão — inicia a API
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]