FROM node:22-bookworm-slim AS web-builder
RUN corepack enable
WORKDIR /build/web
COPY web/package.json web/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY web/ ./
RUN pnpm exec tsc --noEmit && pnpm exec next build
COPY deploy/precompress.mjs /build/precompress.mjs
RUN node /build/precompress.mjs /build/web/.next/static

FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS core-builder
WORKDIR /app/core
COPY core/pyproject.toml core/uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

FROM python:3.12-slim-bookworm AS runtime
RUN apt-get update && apt-get install -y --no-install-recommends nginx libnginx-mod-http-brotli-filter libnginx-mod-http-brotli-static && rm -rf /var/lib/apt/lists/*
RUN useradd -m -u 1000 goodstock
WORKDIR /app
COPY --from=web-builder /usr/local/bin/node /usr/local/bin/node
COPY --from=core-builder /app/core/.venv /app/core/.venv
COPY core/src /app/core/src
COPY core/alembic.ini /app/core/alembic.ini
COPY core/alembic /app/core/alembic
COPY contracts /app/contracts
COPY --from=web-builder /build/web/.next/standalone /app/web
COPY --from=web-builder /build/web/.next/static /app/web/.next/static
COPY --from=web-builder /build/web/public /app/web/public
COPY deploy /app/deploy
RUN sed -i 's/\r$//' /app/deploy/entrypoint.sh && chmod +x /app/deploy/entrypoint.sh && mkdir -p /app/data && chown -R 1000:1000 /app/data /app/web
ENV PATH="/app/core/.venv/bin:$PATH" \
    PYTHONPATH="/app/core" \
    GOODSTOCK_DB_PATH="/app/data/goodstock.db" \
    GOODSTOCK_CONTRACTS_DIR="/app/contracts" \
    GOODSTOCK_INTERNAL_API_URL="http://127.0.0.1:8000" \
    GOODSTOCK_PUBLIC_URL="https://goodstock.up.railway.app" \
    PORT="7860"
USER 1000
EXPOSE 7860
CMD ["/bin/sh", "/app/deploy/entrypoint.sh"]
