FROM node:22-slim AS web-builder
RUN corepack enable
WORKDIR /build/web
COPY web/package.json web/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY web/ ./
RUN pnpm build

FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS core-builder
WORKDIR /app/core
COPY core/pyproject.toml core/uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

FROM python:3.12-slim AS runtime
RUN useradd -m -u 1000 goodstock
WORKDIR /app
COPY --from=core-builder /app/core/.venv /app/core/.venv
COPY core/src /app/core/src
COPY contracts /app/contracts
COPY --from=web-builder /build/web/dist /app/web/dist
RUN mkdir -p /app/data && chown -R 1000:1000 /app/data
ENV PATH="/app/core/.venv/bin:$PATH" \
    PYTHONPATH="/app/core" \
    GOODSTOCK_DB_PATH="/app/data/goodstock.db" \
    GOODSTOCK_CONTRACTS_DIR="/app/contracts" \
    GOODSTOCK_WEB_DIST_DIR="/app/web/dist" \
    PORT="7860"
USER 1000
EXPOSE 7860
CMD ["uvicorn", "src.api.http_app:create_app", "--factory", "--host", "0.0.0.0", "--port", "7860", "--workers", "1"]
