# School ERP Backend (Modular Monolith)

## Quick Start
1. `poetry install`
2. `cp .env.example .env`
3. `alembic upgrade head`
4. `poetry run uvicorn app.main:app --reload`

## Architecture
- Framework: FastAPI
- DB: PostgreSQL + SQLAlchemy async
- Migrations: Alembic
- Auth: JWT + RBAC
- Pattern: Modular Monolith (`app/modules/*`)

## Included Reference Modules
- `auth`: login/refresh/me
- `roles_permissions`: role/permission core models
- `users`: user and user-role mapping
- `students`: production reference module (router/service/repository/models/schemas)

## API Docs
- Swagger: `http://localhost:8000/docs`
- Health: `GET /health/live`
