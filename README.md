# goodstock-workspace

Meta-monorepo de **GoodStock**. Integra el backend de conciliación de inventario, el panel operativo (junto con su tienda virtual demostrativa), los contratos de API y el empaquetado de producción para operar y desplegar toda la plataforma de forma sincronizada.

Todos los scripts de desarrollo, verificación, sincronización de contratos y contenedores están definidos en el [`justfile`](./justfile).

## Repositorios incluidos

- [`core/`](https://github.com/Unnamed-Team/goodstock-core) — Backend API, motor de conciliación de inventario y telemetría en tiempo real.
- [`web/`](https://github.com/Unnamed-Team/goodstock-web) — Panel operativo de GoodStock (producto principal) y tienda virtual demostrativa (Cuadra).

## Tecnologías

- **Orquestación y tareas:** Git Submodules, Just (`justfile`)
- **Contratos:** OpenAPI 3 + generación automática de tipos para el frontend
- **Infraestructura y despliegue:** Docker, Nginx (compresión Brotli), Railway, GitHub Actions

## Prerrequisitos

- Git
- [Just](https://github.com/casey/just)
- Python 3.12+ y [uv](https://docs.astral.sh/uv/)
- Node.js 22+ y [pnpm](https://pnpm.io/) 12+
- Docker *(opcional, para construir y correr la imagen de producción)*

## Inicio rápido

```bash
# 1. Clonar el monorepo junto con los submódulos (core y web)
git clone --recurse-submodules https://github.com/Unnamed-Team/goodstock-workspace.git
cd goodstock-workspace

# 2. Instalar dependencias de backend y frontend
just install

# 3. Actualizar submódulos al último estado remoto (cuando sea necesario)
just pull-all

# 4. Levantar backend y frontend en modo desarrollo (en terminales separadas)
just dev-core
just dev-web

# 5. Sincronizar el contrato OpenAPI y los tipos del frontend tras cambios en la API
just sync-contracts

# 6. Ejecutar toda la verificación (contratos, lint, typecheck, tests y build)
just verify

# 7. Construir y ejecutar el contenedor de producción (opcional)
just build-image
just run-image
```
