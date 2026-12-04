set windows-shell := ["pwsh.exe", "-NoLogo", "-Command"]

default:
    just --list

status:
    git status --short
    git submodule status

pull-all:
    git pull --ff-only
    git submodule update --init --remote --merge

install:
    uv --directory core sync --all-groups
    pnpm --dir web install --frozen-lockfile

sync-contracts:
    uv --directory core run python ../scripts/sync_contracts.py

typecheck:
    uv --directory core run mypy --strict src
    uv --directory core run ty check src
    pnpm --dir web exec tsc --noEmit

lint:
    uv --directory core run ruff check src tests

test:
    uv --directory core run pytest
    pnpm --dir web exec next build

verify: sync-contracts lint typecheck test

dev-core:
    uv --directory core run uvicorn src.api.http_app:create_app --factory --host 0.0.0.0 --port 7860 --reload

dev-web:
    pnpm --dir web exec next dev -p 3000

build-image:
    docker build -t goodstock-mvp:latest .

run-image:
    docker run --rm -p 7860:7860 --env-file .env goodstock-mvp:latest

tunnel:
    cloudflared tunnel --url http://localhost:7860
