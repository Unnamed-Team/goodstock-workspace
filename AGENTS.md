# GoodStock Workspace — Multi-Agent Guidelines

Meta-monorepo for **GoodStock** (`Unnamed-Team`), coordinating the Python backend/engine/vision (`core/`) and TypeScript frontend/3D viewer (`web/`) submodules alongside shared contracts (`contracts/`).

---

## Repository Structure

- `contracts/` — Frozen JSON schemas and API/WebSocket contracts (`ws_events.json`, `catalog_lider_demo.json`, `store_anchors.schema.json`).
- `core/` — Submodule `Unnamed-Team/goodstock-core` (Python / `uv`: FastAPI, SQLite WAL, NumPy/SciPy engine, YOLO vision, 3D pipeline, simulator).
- `web/` — Submodule `Unnamed-Team/goodstock-web` (TypeScript / `pnpm`: Vite, React, Tailwind, React Three Fiber, `/tienda`, `/operaciones`).

---

## Mandatory Multi-Agent Protocol

1. **Exclusive File Ownership**:
   - Sub-agents may only edit files inside their assigned directory.
   - Only the contracts orchestrator (`pirula` / B1) modifies `contracts/` and runs `just sync-contracts`.

2. **Git Worktree Isolation**:
   - Work in dedicated feature branches (`feat/<member>-<module>` or `fix/<member>-<module>`) using `git worktree` inside `core/` or `web/`.
   - Never commit directly to `main`; submit a Pull Request for review before merging.

3. **Verification Gate**:
   - In `core/`: `uv run mypy --strict src` and `uv run pytest` must pass.
   - In `web/`: `pnpm exec tsc --noEmit` and `pnpm build` must pass.

4. **Contract-Driven Development (`DB -> Backend -> OpenAPI -> Frontend`)**:
   - Follow this mandatory implementation priority and sequence for every feature or schema change:
     1. **DB (`core/src/storage/` & domain state)**: persistence tables, migrations, atomic transactions, and RAM mirrors first.
     2. **Backend (`core/src/domain/`, `core/src/engine/`, `core/src/api/`)**: domain logic, FastAPI endpoints, error contracts, and WS payload models second.
     3. **OpenAPI (`just sync-contracts` -> `contracts/openapi.json` -> `web/src/gen/openapi.d.ts`)**: regenerate and verify the canonical OpenAPI schema and TypeScript definitions third.
     4. **Frontend (`web/src/services/`, stores, hooks, components)**: consume generated types exclusively from `web/src/gen/openapi.d.ts` (`ApiSchemas` / `paths`) fourth — never manually duplicate backend DTOs in `web/`.

---

## Shared Coding & Git Standards

- **No Code Comments**: Do not write comments in code unless explicitly requested.
- **No Manual Dependency Edits**: Never edit dependency manifests manually; use `uv add` in `core/` and `pnpm add` in `web/`.
- **Strict Typing**: Prefer `type` aliases over `interface`, forbid `any`, and require explicit return types.
- **Conventional Commits**: Concise, single-line commit messages (`feat`, `fix`, `chore`, `refactor`, `test`, `docs`) with no extended body.
- Follow the submodule-specific rules in `core/AGENTS.md` and `web/AGENTS.md`.
