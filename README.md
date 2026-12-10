# Training Lab

Plataforma personal de análisis de entrenamiento (Strava + Coros): FastAPI + React, desplegada en Vercel con
Postgres en Neon.

## Arquitectura

| Pieza | Tecnología | Producción |
|---|---|---|
| Frontend | React + TypeScript (Vite), pnpm | Vercel (integración Git) |
| Backend | FastAPI, SQLAlchemy, Alembic, uv | Vercel Function en `fra1` (deploy vía CLI desde Actions) |
| Base de datos | PostgreSQL 16 | Neon, AWS eu-central-1 |
| CI/CD | GitHub Actions | CI en cada PR; migraciones + deploy del backend; sync nocturno |

`docker compose` se usa solo para desarrollo local.

## Desarrollo local

Requisitos: Docker, [uv](https://docs.astral.sh/uv/) y pnpm.

1. Variables de entorno:
   - `.env` (raíz): `POSTGRES_PASSWORD` para el Postgres de `docker compose`.
   - `backend/.env`: copia `backend/.env.example` y rellena las credenciales de Strava. `DATABASE_URL` solo hace
     falta si ejecutas el backend fuera de Docker.
2. Backend y base de datos:

   ```sh
   docker compose up --build backend db
   docker compose exec backend alembic upgrade head
   curl localhost:8000/health
   ```

3. Frontend (en `http://localhost:5173`, apunta a `http://localhost:8000` salvo que definas `VITE_API_URL`):

   ```sh
   cd frontend && pnpm install && pnpm dev
   ```

4. Tests y checks:

   ```sh
   cd backend && uv run pytest
   cd frontend && pnpm build && pnpm lint
   ```

## Sincronizar actividades

`POST /strava/sync` está protegido con `SYNC_SECRET` (`Authorization: Bearer`). El frontend no sincroniza; se lanza
desde el workflow nocturno o a mano:

```sh
curl -X POST -H "Authorization: Bearer $SYNC_SECRET" http://localhost:8000/strava/sync
```

## Base de datos en Neon

La app usa la cadena **pooled** (host con `-pooler`) y las migraciones la **directa**. Ambas con el esquema
`postgresql+psycopg://` y los parámetros que da Neon (`sslmode`, `channel_binding`). Guárdalas en
`backend/.env.neon` (ignorado por git), **entre comillas simples**: el `&` de la cadena rompe el `source` si no:

```sh
DATABASE_URL='postgresql+psycopg://...-pooler.../neondb?sslmode=require&channel_binding=require'
DATABASE_URL_UNPOOLED='postgresql+psycopg://.../neondb?sslmode=require&channel_binding=require'
```

Aplicar migraciones desde el Mac y comprobar las tablas (sin instalar `psql`, con la imagen de Postgres):

```sh
cd backend
set -a && source .env.neon && set +a
uv run alembic upgrade head
docker run --rm postgres:16 psql "${DATABASE_URL_UNPOOLED/+psycopg/}" -c '\dt'
```

## Variables de entorno del backend

| Variable | Obligatoria | Descripción |
|---|---|---|
| `STRAVA_CLIENT_ID`, `STRAVA_CLIENT_SECRET` | Sí | App de Strava |
| `DATABASE_URL` | Sí | Conexión de la app (en Neon, la pooled) |
| `DATABASE_URL_UNPOOLED` | No | Conexión directa para Alembic; si falta, usa `DATABASE_URL` |
| `REDIRECT_URI` | No | Callback OAuth de Strava (default: `http://localhost:8000/auth/strava/callback`) |
| `CORS_ORIGINS` | No | Orígenes permitidos, separados por comas (default: `http://localhost:5173`) |
| `SYNC_SECRET` | No | Secreto de `POST /strava/sync`; sin él, el endpoint siempre devuelve 401 |
