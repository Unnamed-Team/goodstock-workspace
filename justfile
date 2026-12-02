set windows-shell := ["pwsh.exe", "-NoLogo", "-Command"]

default:
    @just --list

status:
    git status -sb
    git -C core status -sb
    git -C web status -sb

pull-all:
    git pull --recurse-submodules

[windows]
install:
    if (Test-Path core/pyproject.toml) { uv --directory core sync } else { Write-Host "core/pyproject.toml not initialized yet" }
    if (Test-Path web/package.json) { pnpm --dir web install } else { Write-Host "web/package.json not initialized yet" }

[unix]
install:
    if [ -f core/pyproject.toml ]; then uv --directory core sync; else echo "core/pyproject.toml not initialized yet"; fi
    if [ -f web/package.json ]; then pnpm --dir web install; else echo "web/package.json not initialized yet"; fi

[windows]
sync-contracts:
    @Write-Host "Waiting for contracts/ and generators in core/ and web/ (Phase 0)"

[unix]
sync-contracts:
    @echo "Waiting for contracts/ and generators in core/ and web/ (Phase 0)"

[windows]
typecheck:
    if (Test-Path core/pyproject.toml) { uv --directory core run mypy --strict src } else { Write-Host "core not initialized" }
    if (Test-Path web/package.json) { pnpm --dir web exec tsc --noEmit } else { Write-Host "web not initialized" }

[unix]
typecheck:
    if [ -f core/pyproject.toml ]; then uv --directory core run mypy --strict src; else echo "core not initialized"; fi
    if [ -f web/package.json ]; then pnpm --dir web exec tsc --noEmit; else echo "web not initialized"; fi

[windows]
test:
    if (Test-Path core/pyproject.toml) { uv --directory core run pytest } else { Write-Host "core not initialized" }
    if (Test-Path web/package.json) { pnpm --dir web build } else { Write-Host "web not initialized" }

[unix]
test:
    if [ -f core/pyproject.toml ]; then uv --directory core run pytest; else echo "core not initialized"; fi
    if [ -f web/package.json ]; then pnpm --dir web build; else echo "web not initialized"; fi

verify: typecheck test

build-image:
    docker build -t goodstock-mvp:latest .

tunnel:
    cloudflared tunnel --url http://localhost:7860
