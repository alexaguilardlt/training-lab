# Training Lab — Backlog & Plan de Sprints

> Documento vivo. Se actualiza al final de cada sesión de trabajo (sprint review/retro).
> Rol: Claude actúa como Project Manager / Scrum Master. El código lo escribe el desarrollador (tú).

## Visión del producto
Plataforma personal de análisis de entrenamiento que sincroniza datos reales desde Strava y Coros,
los almacena en una base de datos propia, y permite visualizar evolución, comparar sesiones y calcular
métricas de carga de entrenamiento. Autoalojada en Raspberry Pi, desplegada con Docker + CI/CD vía GitHub Actions.

## Objetivo de aprendizaje (no perder de vista)
- Consolidar Python (backend) y React (frontend) en un proyecto real de principio a fin
- Docker y Docker Compose (multi-servicio)
- CI/CD con GitHub Actions (build, test, deploy)
- Despliegue y operación en Raspberry Pi (DevOps real)
- Aplicar conceptos de Big Data/IA (análisis de series temporales, detección de anomalías)

## Decisiones técnicas
- Backend: Python — FastAPI (recomendado: async nativo, encaja bien con jobs de sync e ideal para exponer luego endpoints de analítica/ML)
- Dependencias Python: uv (`pyproject.toml` + `uv.lock`), sustituye a `requirements.txt` (Sprint 4)
- Base de datos: PostgreSQL — en producción, Neon (AWS eu-central-1). La app usa la cadena pooled (`-pooler`,
  PgBouncer en modo transacción); Alembic usa la directa (`DATABASE_URL_UNPOOLED`)
- Frontend: React (elegido por demanda de mercado laboral sobre Vue)
- Contenedores: Docker + Docker Compose — solo para desarrollo local desde el Sprint 4
- CI/CD: GitHub Actions — CI (uv + pytest) en cada PR; CD: `alembic upgrade head` contra Neon → `vercel deploy
  --prod` del backend; sync nocturno como workflow programado
- Despliegue: Vercel (desde el Sprint 4, la Pi ya no existe). Dos proyectos: `frontend/` (Vite, integración Git
  de Vercel) y `backend/` (FastAPI como Vercel Function en `fra1`, desplegado solo vía CLI desde Actions).
  Histórico: Raspberry Pi con runner self-hosted (Sprints 0-3)
- Fuentes de datos: Strava (conectado) + Coros (conectado), vía OAuth
- Repo: empieza desde cero (se descarta el código de prueba que había en la Pi)

## Épicas e Historias de Usuario

### Épica A — Pipeline de datos
- US1: Conectar cuenta de Strava y Coros (OAuth) para sincronizar actividades automáticamente
- US2: Job programado que trae actividades nuevas cada noche sin intervención manual
- US3: Persistir los datos en base de datos propia (no depender de llamar a la API en cada carga)

### Épica B — Visualización
- US4: Evolución de ritmo/FC/distancia en el tiempo, por deporte (running/ciclismo)
- US5: Comparar entrenamientos similares entre sí
- US6: Calendario tipo "heatmap" de constancia (estilo GitHub contributions)

### Épica C — Analítica / IA
- US7: Métrica de carga de entrenamiento y forma física estimada (training load, fitness/fatigue)
- US8: Detección de riesgo de sobreentrenamiento (carga aguda/crónica anómala)
- US9 (stretch goal): Predicción simple de marca en distancia objetivo según progresión

### Épica D — Infraestructura / DevOps (transversal)
- US10: Repo con estructura /backend /frontend /worker
- US11: Dockerfiles + docker-compose.yml funcional en local
- US12: Pipeline CI (lint + test) en cada Pull Request
- US13: Pipeline CD (build + push imagen + deploy a Raspberry Pi) al mergear a main
- US14: Gestión segura de secrets (tokens OAuth) — nunca en el repo

## Sprint 0 — Infraestructura (en curso)
Objetivo: tener el esqueleto del proyecto corriendo en Docker, con CI en marcha, antes de tocar lógica de negocio.
Orden recomendado (pensado para sesiones de 3-5h/semana, ir tarea a tarea):
- [x] T0.1 — Verificar/instalar Docker + Docker Compose en la Raspberry Pi (por SSH)
- [x] T0.2 — Crear repo en GitHub con estructura `/backend` (FastAPI) y `/frontend` (React)
- [x] T0.3 — Endpoint "hello world" en FastAPI corriendo en local
- [x] T0.4 — Dockerfile del backend, build y run standalone funcionando en local
- [x] T0.4b — docker-compose.yml (backend + Postgres) funcionando en local
- [x] T0.5 — GitHub Actions: pipeline de CI (lint + test) en cada Pull Request
- [x] T0.6a — Instalar y registrar un runner self-hosted de GitHub Actions en la Raspberry Pi
- [x] T0.6b — GitHub Actions: pipeline de CD (build nativo + `docker compose up -d`) al mergear a main
- [ ] US14 — Gestión segura de secrets (tokens OAuth) desde el principio, nunca en el repo

## Sprint 1 — Vertical Slice (en curso)
Objetivo: un flujo completo end-to-end funcionando en la Pi.
- [x] T1.1 — Registrar aplicación en el portal de desarrolladores de Strava (Client ID + Client Secret)
- [x] T1.2 — Gestión de secrets: `.env` local (fuera de git) con las credenciales de Strava
- [x] T1.2b — Asegurar que el `.env` de producción sobrevive al `git clean` del runner (copiado desde ruta externa)
- [x] T1.3 — Endpoint backend que inicia el flujo OAuth (redirige a Strava)
- [x] T1.4a — Configurar SQLAlchemy + Alembic, modelar `strava_accounts`, aplicar migración en local
- [x] T1.4b — Aplicar la migración también en la Pi (producción) como parte del pipeline
- [x] T1.4c — Endpoint de callback: intercambiar el `code` por tokens y guardarlos en BD
- [x] T1.5a — Modelo de datos `activities` + migración
- [x] T1.5b — Lógica de refresco de token (refresh_token) cuando el access_token caduca
- [x] T1.5c — Script de sincronización: pedir actividades a Strava y guardarlas (sin duplicados)
- [x] T1.5d — Programar la ejecución periódica (cron en la Pi)
- [x] T1.5e — Sync incremental (usar `after` en vez de repasar todo el historial en cada ejecución)
- [x] T1.6a — Arrancar proyecto React (Vite + TypeScript), conectividad básica con el backend
- [x] T1.6b — Dockerizar el frontend y desplegarlo en la Pi (CD)
- [x] T1.6c — Gráfica real de ritmo/distancia con las actividades sincronizadas
  - [x] T1.6c-1 — Backend: endpoint `GET /activities` (solo `activity_type=Run`, ordenado por `start_date`),
    devuelve ritmo (`pace_per_km`) ya calculado vía un response model de Pydantic
  - [x] T1.6c-2 — Frontend: instalar Recharts, componente que hace fetch a `/activities` y pinta ritmo/distancia
    en el tiempo
- [x] T1.6d — Botón/carga automática de sincronización desde el frontend
  - [x] T1.6d-1 — Frontend: `api/strava.ts` con `syncActivities()` (llama a `POST /strava/sync`)
  - [x] T1.6d-2 — Frontend: `useActivities` expone `refetch()` para poder re-consultar `/activities/` bajo demanda
  - [x] T1.6d-3 — Frontend: al montar `App.tsx`, sincroniza en paralelo a la carga de la gráfica (sin esperar);
    si `actividades_nuevas > 0`, dispara `refetch()`
- [ ] (Coros se aborda como iteración posterior, una vez Strava funcione de punta a punta)
- [x] (Filtro por año en la gráfica de ritmo/distancia y en el heatmap — implementado el 2026-07-31 vía
  `YearSelect` + `lib/yearFilter.ts`. El filtro por mes dentro de un año concreto sigue sin resolver, y el
  `XAxis` de la gráfica de ritmo sigue siendo categórico, no una escala de tiempo real — pendiente si hace falta.)

## Sprint 2 — Épica B: Visualización (en curso)
Objetivo: ampliar la app con más vistas de análisis sobre las actividades ya sincronizadas.
- [x] T2.1 — US6: Heatmap de constancia (calendario estilo GitHub contributions), coloreado por distancia total
  del día (no por conteo — con 1 actividad/día como mucho, el conteo no da variación visual real)
  - [x] T2.1a — Backend: endpoint `GET /activities/heatmap`, agregación por día en SQL (`GROUP BY` fecha,
    `SUM(distance_meters)`), solo `activity_type=Run`, con su propio schema de salida (distinto de `ActivityOut`).
    Definición concreta para retomar mañana:
    - Query: `db.query(func.date(Activity.start_date), func.sum(Activity.distance_meters))` + `.filter(activity_type
      == "Run")` + `.group_by(func.date(Activity.start_date))` + `.all()` (recordar: `func` viene de `sqlalchemy`,
      y el resultado son tuplas `(fecha, distancia_total)`, no objetos `Activity`)
    - Schema nuevo en `schemas.py`: `DailyDistance` con `date: date` y `distance_meters: float`
    - Ruta: `@activities_router.get("/heatmap", response_model=list[DailyDistance])`, mismo router que ya existe
    - Sin parámetros de fecha en esta primera versión (igual que `/activities/`: devuelve todo el histórico)
  - [x] T2.1b — Frontend: `api/` + `types/` + hook para el nuevo endpoint (mismo patrón por capas que `activities`)
  - [x] T2.1c — Frontend: componente `HeatmapCalendar` con CSS Grid a mano (sin librería nueva), color por
    distancia del día
- [x] T2.2 — Filtro por año, aplicado tanto a la gráfica de ritmo/distancia como al heatmap
  - [x] T2.2a — Frontend: `lib/yearFilter.ts` (`getAvailableYears`, `filterActivitiesByYear`) y componente
    presentacional `YearSelect`
  - [x] T2.2b — Frontend: `generateDateRange` pasa de "últimos 365 días" a "1 de enero-31 de diciembre de un año
    concreto"; `HeatmapCalendar` recibe `year` como prop
- [ ] (Idea futura, sin planificar y deliberadamente aparcada por sobre-alcance: clasificar cada sesión —
  rodaje/series/tirada larga — para enriquecer el heatmap y alimentar US7 (carga de entrenamiento). Requeriría:
  guardar `average_heartrate` de Strava (columna nueva + migración + actualizar el sync), y clasificar de forma
  RELATIVA al propio histórico del corredor vía percentiles, no con umbrales absolutos de ritmo — un mismo ritmo
  significa cosas distintas para corredores distintos. Sin resolver: si haría falta re-sincronizar el histórico
  ya guardado para rellenar ppm retroactivamente. Aparcado el 2026-07-29 por escalar demasiado para una sesión —
  retomar solo si hay ganas reales de meterse en analítica de series temporales, no como progresión automática)

## Sprint 3 — Épica C: Analítica (en curso)
Objetivo: primera métrica de carga de entrenamiento, con tests desde el principio.
- [x] T3.1 — US7/US8: Carga de entrenamiento (ACWR — Acute:Chronic Workload Ratio), usando `moving_time_seconds`
  como proxy de carga (sin pulsaciones todavía). Media móvil de 7 días (aguda) frente a media móvil de 28 días
  (crónica); el mismo ratio sirve tanto para "forma física estimada" (US7) como para detectar riesgo de
  sobreentrenamiento (US8, ratio muy por encima de 1).
  - [x] T3.1a — Backend: función pura de cálculo (dado un histórico diario de carga ya "densificado" — con 0 en
    los días de descanso, no solo los días con actividad — devuelve carga aguda/crónica/ratio por día), con
    tests `pytest` desde el principio (primera vez que se testea lógica de negocio en el proyecto)
  - [x] T3.1b — Backend: endpoint que expone la serie temporal (fecha, carga_aguda, carga_cronica, ratio)
  - [x] T3.1c — Frontend: gráfica (Recharts) del ratio en el tiempo, con referencia visual de la "zona segura"
    (aprox. 0.8-1.2)
- [ ] (Idea futura, sin planificar: `TrainingLoadChart` muestra todo el histórico (2014-2026) sin filtrar por
  año como sí hacen la gráfica de ritmo y el heatmap — con 12 años de datos comprimidos, la gráfica es difícil
  de leer punto a punto. `useTrainingLoad`/el endpoint no soportan filtro de año todavía)

## Sprint 4 — Migración a la nube (pendiente)
Objetivo: sustituir la Raspberry Pi por Vercel (front + back) y Neon (Postgres), con migraciones y sync nocturno
en GitHub Actions. Docker compose queda solo para desarrollo local. Cada tarea va en su propia rama y su propio PR.
Leyenda: 🧑 = a mano (paneles, cuentas, secretos) · 🤖 = lo puede hacer Claude (código, workflows, verificación).

Decisiones tomadas (2026-12-10):
- `POST /strava/sync` protegido con `SYNC_SECRET` (header `Authorization: Bearer`). El frontend deja de sincronizar
  al cargar (un secreto no puede ir en el bundle). Los GET de datos siguen públicos.
- Backend: deploy con Vercel CLI desde Actions, **después** de `alembic upgrade head`. Auto-deploy por Git
  desactivado en el proyecto backend. Frontend: integración Git de Vercel (no tiene migraciones).
- Región: Neon en AWS eu-central-1 y Vercel Functions en `fra1`.
- Carga inicial del histórico: script ejecutado desde el Mac contra Neon, reutilizando `sync_activities()`.

- [x] T4.0 — Neutralizar el CD de la Pi (`chore/disable-pi-cd`)
  - 🤖 Borrar `.github/workflows/cd.yml`. Si no, cada merge a main deja un job esperando a un runner que ya no
    existe.
  - 🧑 GitHub → Settings → Actions → Runners: eliminar el runner `personal-server` (aparece offline).
- [x] T4.1 — Backend a uv (`chore/backend-uv`)
  - 🤖 `uv init --bare` en `backend/` y `uv add` de las dependencias directas (fastapi, sqlalchemy, alembic,
    psycopg[binary], pydantic-settings, httpx, uvicorn[standard]); `uv add --dev pytest`. Generar `uv.lock` y
    `.python-version` (3.12). Borrar `backend/requirements.txt` y el `requirements.txt` duplicado de la raíz.
  - 🤖 `backend/Dockerfile` con uv (`uv sync --frozen --no-dev`). CI con `astral-sh/setup-uv` + `uv sync` +
    `uv run pytest`.
  - Verificación: `uv run pytest` en local, `docker compose up --build` levanta `/health` y el CI del PR en verde.
- [x] T4.2 — Configuración lista para la nube (`refactor/cloud-config`)
  - 🤖 `config.py`: `database_url` obligatoria (sin el default con contraseña `admin1234`), `cors_origins` como
    lista desde env, `sync_secret` y `redirect_uri` con default a `localhost`. `main.py`: CORS desde
    `settings.cors_origins`. `database.py`: `NullPool` + `connect_args={"prepare_threshold": None}` (psycopg 3 +
    PgBouncer en modo transacción). `alembic/env.py`: usar `DATABASE_URL_UNPOOLED` si existe y, si no,
    `database_url`. Actualizar `.env.example`.
  - 🤖 Test de que `/health` sigue funcionando con la nueva config. Docker compose local sigue funcionando.
- [x] T4.3 — Proteger `POST /strava/sync` y quitar el auto-sync del frontend (`feat/protect-sync`)
  - 🤖 Dependencia FastAPI que compara `Authorization: Bearer <SYNC_SECRET>` (con `secrets.compare_digest`) y
    devuelve 401 si no coincide. Tests de pytest para 401/200 (sync mockeado). `sync_secret` es opcional desde
    T4.2: si no está configurado, el endpoint también devuelve 401.
  - 🤖 Frontend: quitar la llamada a `syncStravaActivities()` del `useEffect` de `App.tsx` y borrar
    `api/strava.ts` (y su tipo) si queda sin uso.
  - 🧑 Generar el secreto (`openssl rand -hex 32`) y guardarlo en tu gestor de contraseñas.
  - Hasta el sync nocturno, lanzarlo a mano:
    `curl -X POST -H "Authorization: Bearer $SYNC_SECRET" http://localhost:8000/strava/sync`
- [ ] T4.4 — Base de datos en Neon + migraciones (`chore/neon-setup`; el PR solo actualiza docs/README)
  - 🧑 Crear la cuenta y el proyecto en Neon (región AWS eu-central-1, Postgres 16 como en local). Copiar las dos
    cadenas: pooled y directa. Cambiar el esquema a `postgresql+psycopg://`.
  - 🧑/🤖 Desde el Mac: `DATABASE_URL=<pooled> DATABASE_URL_UNPOOLED=<directa> uv run alembic upgrade head`
    (`DATABASE_URL` es obligatoria aunque solo se migre: `env.py` importa `app.database`). Verificar con `psql` (`\dt`):
    `strava_accounts`, `activities` y `alembic_version`.
- [ ] T4.5 — Backend en Vercel (`feat/vercel-backend`)
  - 🤖 `[tool.vercel] entrypoint = "app.main:app"` en `pyproject.toml`. `backend/vercel.json` con
    `regions: ["fra1"]`, `maxDuration` (60 s basta para el sync incremental), `excludeFiles` (tests) y
    `git.deploymentEnabled: false`.
  - 🧑 Crear la cuenta de Vercel e importar el repo como proyecto `training-lab-api`, con Root Directory
    `backend/`. Variables de entorno (Production): `DATABASE_URL` (pooled), `STRAVA_CLIENT_ID`,
    `STRAVA_CLIENT_SECRET`, `REDIRECT_URI` (`https://<api>.vercel.app/auth/strava/callback`), `CORS_ORIGINS`,
    `SYNC_SECRET`. Primer deploy a mano con `vercel deploy --prod` desde `backend/`.
  - Verificación: `/health` 200, `/activities/` devuelve `[]` (BD vacía) y `/strava/sync` sin header da 401.
- [ ] T4.6 — Redirect URI de Strava, reconexión OAuth y carga inicial (`feat/initial-sync-script`)
  - 🧑 Strava → Settings → My API Application: cambiar "Authorization Callback Domain" de `personal-server.local`
    al dominio de la API en Vercel. `localhost` sigue permitido para desarrollo.
  - 🧑 Abrir `https://<api>/auth/strava/login` y autorizar. El token queda guardado en `strava_accounts` en Neon.
  - 🤖 Script `backend/app/scripts/sync.py` (`uv run python -m app.scripts.sync`) que recorre las cuentas y llama a
    `sync_activities()`, igual que el endpoint pero sin límite de tiempo. Lo ejecutas desde el Mac con
    `DATABASE_URL` apuntando a Neon. Es idempotente: si se corta, se relanza.
  - Verificación: unas 295 actividades en Neon; una segunda ejecución devuelve 0 nuevas.
- [ ] T4.7 — Frontend en Vercel (`feat/vercel-frontend`)
  - 🧑 Importar el repo como segundo proyecto, `training-lab`, con Root Directory `frontend/` (Vercel detecta
    Vite). Variable de entorno `VITE_API_URL=https://<api>.vercel.app`, que se lee en build: si cambia, hay que
    redeployar. Añadir la URL del front a `CORS_ORIGINS` del backend y redeployar el backend.
  - 🤖 Revisar que no queda ninguna URL hardcodeada y que `pnpm build` pasa. Verificación en navegador con
    Playwright: las tres gráficas cargan y no hay errores de CORS en consola.
- [ ] T4.8 — Nuevo CD en GitHub Actions (`ci/vercel-cd`)
  - 🤖 `cd.yml` para push a main, con `concurrency` para no solapar deploys. Job `migrate` (`setup-uv`,
    `uv run alembic upgrade head` con el secret `DATABASE_URL_UNPOOLED`) → job `deploy-backend` (`needs: migrate`;
    `vercel pull` + `vercel build --prod` + `vercel deploy --prebuilt --prod`) → smoke test con `curl -f /health`.
  - 🧑 Crear un token en Vercel. GitHub Secrets: `VERCEL_TOKEN`, `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID` (backend) y
    `DATABASE_URL_UNPOOLED`.
  - Verificación: un PR trivial → merge → migración y deploy en verde → `/health` responde.
- [ ] T4.9 — Sync nocturno programado (`ci/scheduled-sync`)
  - 🤖 `.github/workflows/sync.yml`: `schedule: cron "0 2 * * *"` (UTC; equivale a 03:00 o 04:00 en España según
    sea horario de invierno o de verano) + `workflow_dispatch`. Hace `curl -fsS --retry 3 -X POST -H
    "Authorization: Bearer $SYNC_SECRET" $API_URL/strava/sync`.
  - 🧑 GitHub Secrets: `SYNC_SECRET` y `API_URL`.
  - Verificación: lanzarlo a mano con `workflow_dispatch` y ver la respuesta `{"actividades_nuevas": N}` en el log.
- [ ] T4.10 — Limpieza de la Pi (`chore/remove-pi-leftovers`)
  - 🤖 `docker-compose.yml` solo para desarrollo: quitar `restart: unless-stopped` y el build arg
    `VITE_API_URL: http://personal-server.local:8000`. El servicio `frontend` (nginx) se quita, porque en local se
    usa `pnpm dev`. Si quieres conservarlo, que apunte a `localhost`. Borrar `frontend/Dockerfile` si se quita el
    servicio. Borrar `backend/app/_debug_refresh.py`. Comprobar con `grep` que no queda ningún `personal-server`
    fuera de `backlog.md`. README: cómo arrancar en local y cómo se despliega ahora.

Riesgos:
- **Límite de 300 s por petición (Vercel Hobby):** el sync incremental tarda segundos, pero un sync tras meses sin
  ejecutarse podría acercarse al límite. Mitigación: script del Mac (T4.6) para backfills.
- **Prepared statements + PgBouncer:** sin `prepare_threshold=None` aparecen errores intermitentes del tipo
  `prepared statement "_pg3_x" does not exist`.
- **Migraciones por el pooler:** pueden fallar o colgarse. Siempre se usa la cadena directa.
- **Cold starts:** Neon escala a cero y la Function arranca en frío. La primera carga del día puede tardar 1-3 s.
- **Cron de GitHub:** puede retrasarse y en repos públicos se desactiva tras 60 días sin commits. GitHub avisa por
  email: hay que reactivarlo a mano.
- **Ventana sin CD:** entre T4.0 y T4.8 no hay deploy automático. Hasta T4.8, los deploys y las migraciones se
  hacen a mano.
- **API pública:** los GET exponen el historial de actividades a quien conozca la URL. Se acepta conscientemente
  por ahora (datos no sensibles). Proteger la lectura sería otro sprint.
- **Strava:** una app nueva tiene "athlete capacity" de 1, así que nadie más puede conectar su cuenta. Conviene
  confirmarlo en el panel.
- **Previews del frontend en Vercel:** apuntan a la API de producción y CORS las bloqueará (orígenes dinámicos).
  Se aceptan rotas o se añade un patrón de previews más adelante.
- **Secretos:** nunca en el repo. Viven en Vercel (runtime), en GitHub Secrets (CI) y en `backend/.env` local
  (gitignored). `.env.example` se mantiene actualizado.

Decisiones pendientes (no bloquean empezar):
- Plan Hobby o Pro de Vercel. Hobby basta salvo que el sync necesite más de 300 s.
- Conservar o no el servicio `frontend` (nginx) en docker compose local (T4.10). Recomendación: quitarlo.
- Neon branching para PRs (BD efímera por PR): fuera de alcance, queda como idea futura.

## Definition of Done
- Pasa lint + tests en CI
- Se despliega solo a Vercel al mergear a main (backend tras aplicar migraciones contra Neon)
- Funciona de extremo a extremo (no solo en local)

## Registro de sincronización (Sync Log)
- 2026-07-22 — Backlog inicial creado a partir de sesión de planificación con Claude (PM/Scrum Master).
- 2026-07-22 — Decisión: se descarta el prototipo previo en la Pi, repo nuevo desde cero. Backend en Python/FastAPI
  (para reforzar Python). Frontend en React (priorizado sobre Vue por demanda de mercado laboral). Docker en la Pi
  pendiente de confirmar instalación — primera tarea de Sprint 0 (T0.1).
- 2026-07-22 — T0.1 y T0.2 completadas: Docker instalado en la Pi, repo creado y pusheado a GitHub.
  Preferencia de trabajo del desarrollador: explicar el "por qué" de cada paso (formato curso), no solo comandos —
  conoce lo básico pero quiere entender bien los fundamentos.
- 2026-07-22 — T0.3 completada: FastAPI "hello world" + /health funcionando en local (resuelto ModuleNotFoundError
  ejecutando con `python -m uvicorn` en vez de `uvicorn` directo).
- 2026-07-22 — T0.4 completada: Dockerfile del backend construido y probado standalone (`docker build` + `docker run`),
  /health responde correctamente desde el contenedor.
- 2026-07-22 — T0.4b completada: docker-compose.yml con backend + Postgres funcionando en local, ambos servicios
  arriba y /health respondiendo.
- 2026-07-22 — T0.5 completada: pipeline de CI en GitHub Actions verde (tras corregir que `.github/workflows/`
  no se había subido por estar en el directorio equivocado).
- 2026-07-22 — Decisión de despliegue: runner self-hosted de GitHub Actions instalado en la propia Raspberry Pi
  (Pi confirmada como aarch64), en vez de build multi-arch + SSH desde runner de GitHub. Evita exponer la Pi a
  internet y elimina la necesidad de QEMU/multi-arquitectura.
- 2026-07-22 — Tarjeta SD original sin espacio (6.8GB, 100% usado); reflasheada con Raspberry Pi OS Lite (64-bit)
  en tarjeta de 32GB, hostname `personal-server`, SSH por clave pública. Docker reinstalado y verificado
  (`docker run hello-world` correcto, arm64v8).
- 2026-07-23 — T0.6a completada: runner self-hosted registrado (tras reintentar con token fresco, el primero había
  caducado) e instalado como servicio systemd — activo y en verde "Idle" en GitHub.
- 2026-07-23 — **Sprint 0 CERRADO.** T0.6b completada y verificada end-to-end: PR → CI verde → merge → CD despliega
  automáticamente en la Pi vía runner self-hosted → /health responde en `personal-server.local:8000`. Toda la
  infraestructura (repo, Docker, Postgres, CI, CD) funcionando. Arranca Sprint 1 (Épica A: pipeline de datos).
- 2026-07-23 — T1.1 completada: app registrada en Strava (Client ID/Secret obtenidos, callback domain =
  personal-server.local). T1.2 completada: pydantic-settings + .env (gitignored) + .env.example. Bug encontrado y
  resuelto: `pip freeze` se ejecutó con el entorno base de conda activo en vez del `.venv` del proyecto, generando
  un requirements.txt roto — lección aprendida, verificar siempre `which pip` antes de instalar/congelar deps.
  Siguiente: T1.3 (endpoint que inicia el flujo OAuth).
- 2026-07-23 — T1.4a completada tras varias vueltas de depuración real: `target_metadata` quedó en `None` la
  primera vez (línea por defecto de la plantilla sobrescribía el import); después una migración autogenerada
  vacía (`models.py` importado pero sin registrar ninguna tabla, y luego se descubrió que el archivo no estaba
  ni siquiera guardado en disco); y una `alembic_version` fantasma en la BD sin migración real detrás, que obligó
  a resetear con `DROP TABLE alembic_version`. Confirmado con `\dt`: `strava_accounts` existe en local.
  Buena lección de depuración: verificar el contenido real de los archivos en disco antes de seguir iterando a
  ciegas. Siguiente: T1.4b (aplicar la misma migración en la Pi vía el pipeline de CD).
- 2026-07-23 — CI fallaba por falta de STRAVA_CLIENT_ID/SECRET en el runner hosted (esperado, se resolvió con env
  vars de prueba en el step de tests). Se detectó un problema más importante: `actions/checkout` hace `git clean
  -ffdx` en cada ejecución, que borraría un `.env` puesto a mano dentro del workspace del runner self-hosted
  (aunque esté gitignored). Solución: `.env` real de producción vive en `~/secrets/training-lab/backend.env`
  (fuera de cualquier repo git) y un paso del workflow de CD lo copia a `backend/.env` tras el checkout, antes de
  construir. T1.2b pendiente de confirmar en la Pi.
- 2026-07-23 — Bug de contraseñas de Postgres: `POSTGRES_PASSWORD` estaba duplicado a mano en `db` y `backend`
  (desincronizados), y luego un paso duplicado en `cd.yml` copiaba el `.env` de la raíz *después* de construir y
  migrar, no antes. Solución: variable `POSTGRES_PASSWORD` unificada vía `.env` de raíz + `${POSTGRES_PASSWORD}`
  en docker-compose.yml, y un único paso de copia de env files bien posicionado antes de construir.
  Preferencia de trabajo añadida: etiquetar siempre cada bloque de comandos con dónde se ejecuta (Mac/repo local,
  SSH en la Pi, o GitHub/navegador), para no perder el hilo entre entornos.
- 2026-07-23 — T1.4b completada (tras una sesión larga de depuración). Causa raíz real de toda la cadena de fallos
  de autenticación: en `docker-compose.yml` faltaba el símbolo `$` en `{POSTGRES_PASSWORD}` dentro de
  `DATABASE_URL` — Compose solo interpola `${VARIABLE}` con el signo dólar; sin él es texto literal. Ningún reset
  de volumen podía arreglarlo porque el valor nunca fue el correcto. Verificado end-to-end: CD en verde,
  `strava_accounts` y `alembic_version` presentes en la Pi. Lección: cuando un mismo síntoma persiste tras varios
  intentos de arreglo distintos, revisar el archivo real caracter a caracter en vez de seguir iterando sobre la
  misma hipótesis. Siguiente: T1.4c (endpoint de callback real).
- 2026-07-23 — T1.4c completada y verificada end-to-end en producción: flujo OAuth completo (login → consentimiento
  en Strava → callback → tokens guardados en `strava_accounts` en la Pi). De paso se corrigió `expires_at` para
  guardar con timezone (`DateTime(timezone=True)`), vía nueva migración. Cierra la épica de autenticación.
  Siguiente: T1.5 (sincronización de actividades), desglosada en modelo de datos, refresco de token, llamada a
  la API y programación periódica.
- 2026-07-24 — T1.5b completada y verificada en la Pi (token y refresh_token rotados correctamente, expires_at
  saltó ~6h al futuro). Sesión de depuración instructiva sobre cómo funciona Docker sin bind mounts: `scp` a la Pi
  no mete nada en un contenedor ya construido (hace falta `--build` después, siempre); un `git clean` del checkout
  del runner borra archivos no trackeados (como el script de depuración) entre ejecuciones del CD; y de nuevo el
  patrón `python archivo.py` vs `python -m paquete.modulo` para la resolución de imports. Siguiente: T1.5c
  (llamar a la API de actividades de Strava y guardarlas, de forma idempotente).
- 2026-07-24 — T1.5c completada: todas las actividades de Strava descargadas y guardadas, sincronización
  confirmada idempotente (segunda ejecución trae 0 nuevas). T1.5d completada: systemd timer diario a las 03:00
  con `Persistent=true`. Bug encontrado: el script `.sh` funcionaba ejecutado a mano (bash oculta silenciosamente
  errores de formato de ejecutable y reintenta como shell script) pero fallaba bajo systemd con "Exec format
  error" (probablemente CRLF en el archivo creado por heredoc) — resuelto invocando explícitamente
  `ExecStart=/bin/bash /ruta/al/script.sh` en vez de depender del shebang.
  **ÉPICA A (pipeline de datos) CERRADA.** Queda pendiente Coros como iteración futura (fuera de este sprint).
  Siguiente: T1.6, Épica B (visualización) — primera gráfica en React.
- 2026-07-24 — T1.5e completada: sync incremental con `after` (basado en la fecha de la última actividad
  guardada + margen de 1 día), verificado en producción. El sync ya es barato de llamar con frecuencia — abre la
  puerta a dispararlo también al cargar el frontend, además del cron nocturno, sin preocuparse por cuota de la
  API. Ahora sí, siguiente: T1.6 (primera gráfica en React).
- 2026-07-23 — T1.5a completada y desplegada en la Pi. Episodio adicional de depuración: una migración vacía
  aplicada localmente (mismo patrón de T1.4a: modelo con typo `iid` en vez de `id` detectado a tiempo gracias a
  revisar el `cat` antes de aplicar) dejó la BD apuntando a una revisión borrada; resuelto con
  `alembic stamp --purge`, que fija la revisión actual sin intentar recalcular el camino desde el historial.
  Tabla `activities` con FK a `strava_accounts` y `strava_activity_id` como `BigInteger` (para evitar overflow).
  Siguiente: T1.5b (lógica de refresco de token).
- 2026-07-24 — T1.6a completada (Vite+React+TS, CORS, conectividad real backend↔frontend). T1.6b completada:
  build multi-etapa (Node para compilar, nginx para servir), con dos lecciones de reproducibilidad de builds:
  usar el gestor de paquetes real (pnpm vía Corepack, no asumir npm) y fijar versiones exactas de Node/pnpm
  coherentes con el entorno local en vez de `@latest` (que rompió el build al resolver una versión de pnpm que
  exigía Node 22+, incompatible con la imagen base elegida). Frontend servido en la Pi vía nginx en el puerto 3000.
  Siguiente: T1.6c (gráfica real de actividades).
- 2026-07-28 — T1.6c desglosada en dos subtareas tras sesión de planificación. Decisiones: librería de gráficos
  Recharts (API declarativa por componentes, encaja con React frente a Chart.js/D3); el cálculo de ritmo
  (`pace_per_km`) se hace en el backend (centraliza la lógica de negocio, útil de cara a cuando Coros alimente la
  misma gráfica) en vez de en el frontend; la primera versión de la gráfica solo incluye actividades tipo `Run`
  (el ritmo en min/km no aplica a ciclismo). Siguiente: T1.6c-1 (endpoint `GET /activities`).
- 2026-07-28 — T1.6c-1 completada y desplegada en la Pi (PR #11 + PR #12 de fix). Dos lecciones de datos reales
  vs. datos de prueba: (1) `ActivityOut` se definió por error heredando de `Base` (SQLAlchemy) en vez de
  `BaseModel` (Pydantic) — confusión fácil al tener ambas clases visualmente cerca; se separó en `app/schemas.py`,
  dedicado solo a contratos de API, distinto de `models.py` (solo tablas). (2) En producción una actividad `Run`
  real con `distance_meters=0` (probablemente un toque accidental en Strava) tumbaba el endpoint con
  `ZeroDivisionError` — no se detectó en local hasta reproducirlo a propósito insertando una fila igual; resuelto
  añadiendo `Activity.distance_meters > 0` al filtro. Pendiente de vigilar: al menos una actividad con
  `start_date` en el epoch de Unix (1970), dato corrupto que puede distorsionar el eje temporal de la gráfica —
  se decidirá si se filtra al construir T1.6c-2. Ritmo (`pace_per_km`) se calcula en el backend como minutos
  decimales (p.ej. 5.83 = 5 min 50 s); formatearlo a `MM:SS` queda para el frontend. Siguiente: T1.6c-2
  (componente React con Recharts).
- 2026-07-29 — T1.6c-2 completada. **T1.6c CERRADA** (primera gráfica real del proyecto). Arquitectura de
  frontend definida por capas (`types/` → `api/` → `hooks/` → `components/`), pensada para reutilizarse cuando
  lleguen más vistas (US5 comparar, US6 heatmap): `types/activity.ts` (contrato), `api/activities.ts` (fetch
  tipado), `hooks/useActivities.ts` (estado + ciclo de vida), `components/charts/PaceDistanceChart.tsx`
  (100% presentacional, sin fetch). Decisión aparcada para cuando haya varias páginas: introducir `pages/` +
  React Router, y considerar TanStack Query si varios widgets de un futuro dashboard acaban duplicando peticiones
  a la misma API. Verificado con datos reales de producción (295 actividades vía
  `VITE_API_URL=http://personal-server.local:8000 pnpm dev`, sin desplegar nada): la actividad con fecha de 1970
  no rompe el eje porque el `XAxis` de Recharts es categórico por defecto (posiciona por orden de lista, no por
  tiempo real) — no hizo falta filtrarla. Idea futura sin planificar: filtro por mes/año en la gráfica (con 295
  puntos se ve apretada); si se aborda, revisar entonces si conviene pasar el eje X a una escala temporal real.
  Bugs de aprendizaje de esta sesión: arrow function con `{}` sin `return` explícito (el componente devolvía
  `undefined`, TypeScript lo señaló en el sitio de uso en `App.tsx`, no en el archivo de origen); `ResponsiveContainer`
  con `height="100%"` no funciona sin que toda la cadena de contenedores padre tenga alto explícito (a diferencia
  del ancho, que sí se comporta así por defecto en CSS) — resuelto con alto fijo en píxeles; tipado genérico de
  Recharts en `Tooltip`/`YAxis` (`ValueType | undefined`) requiere estrechar el tipo con `typeof` antes de pasarlo
  a una función que espera `number`. Siguiente: T1.6d (botón/carga automática de sincronización desde el
  frontend).
- 2026-07-29 — T1.6d desglosada tras sesión de diseño. Descartada la idea inicial de comprobar si la última
  actividad es "de hoy o ayer" antes de decidir sincronizar (añadía complejidad de comparación de fechas/husos
  horarios sin resolver mejor el problema real). Diseño final, más simple: sincronizar siempre al entrar a la
  app, sin condición — apoyado en que el sync ya es barato e idempotente (T1.5e). La gráfica se pinta primero con
  lo que ya hay en BD (rápido, no bloquea), y el sync corre en paralelo; si trae actividades nuevas, se vuelve a
  pedir `/activities/` para refrescar. Siguiente: T1.6d-1 (`api/strava.ts`).
- 2026-07-29 — T1.6d completada. **Sprint 1 (Vertical Slice) prácticamente cerrado** — solo queda Coros como
  iteración futura fuera de alcance. Verificado apuntando el frontend local a la API real de la Pi
  (`VITE_API_URL=http://personal-server.local:8000 pnpm dev`) en vez de a Postgres local (que solo tiene la
  cuenta de prueba con tokens falsos, insuficiente para probar un sync real). Bug real cazado antes de comitear:
  una llamada a `syncStravaActivities()` colocada por error en el cuerpo del componente (no dentro de
  `useEffect`) se re-ejecutaba en cada render — al no estar dentro del ciclo de vida controlado por React,
  disparaba un `POST /strava/sync` sin control en cada actualización de estado. Siguiente: revisar backlog para
  decidir el siguiente sprint (Épica B completa: US5 comparar, US6 heatmap; o Épica C analítica; o limpiar deuda
  técnica menor pendiente — el `{status}` roto en `App.tsx` que silenciosamente resuelve contra el global
  `window.status` del navegador).
- 2026-07-29 — Revisión de sprint: **Sprint 1 cerrado**. Corregida una casilla desincronizada del backlog
  (T1.5c aparecía sin marcar pese a estar completada y documentada desde el 2026-07-24 — lección: no fiarse solo
  de las casillas, contrastar con el Sync Log). Arranca **Sprint 2, Épica B (visualización)**, empezando por US6
  (heatmap de constancia) en vez de US5 (comparar entrenamientos) — más sencillo conceptualmente (agregación por
  día vs. UI de selección/comparación) y buen sitio para consolidar antes de algo más rico en interacción.
  Decisiones: el heatmap cuenta solo actividades `Run` (consistente con la gráfica de ritmo); la agregación por
  día se hace en el backend vía SQL (`GROUP BY` fecha), no trayendo todas las filas crudas al frontend; la
  rejilla visual se construye con CSS Grid a mano en vez de una librería tipo `react-calendar-heatmap` (Recharts
  no trae un componente de este tipo, y no se quiere añadir una dependencia nueva solo para esto). Siguiente:
  T2.1a (endpoint `GET /activities/heatmap`).
- 2026-07-29 — Corrección de rumbo: la conversación escaló T2.1 de "heatmap simple" a un diseño de clasificación
  de sesiones por percentiles + pulsaciones + posible backfill de histórico, sin pausar a comprobar si seguía
  aportando valor para una sesión de aprendizaje de 3-5h/semana. Se para a tiempo y se vuelve a un T2.1 pequeño y
  cerrable: heatmap coloreado por distancia total del día (en vez de conteo, que con ~1 actividad/día no aporta
  variación visual). Lo demás queda aparcado como idea futura, explícitamente no planificada. Lección de proceso:
  cuando una tarea de "esta sesión" empieza a necesitar decisiones de "esta épica entera", parar a validar
  alcance antes de seguir añadiendo capas.
- 2026-07-30 — **T2.1 (US6, heatmap de constancia) completada y desplegada.** Backend: `GET /activities/heatmap`
  con `GROUP BY` + `func.sum`/`func.date` de SQLAlchemy (primera vez agregando en SQL en vez de traer filas
  completas — el resultado son tuplas, no objetos `Activity`). Frontend: capas nuevas `lib/dateRange.ts`
  (generación de 365 días con relleno a lunes, reutilizado también por mes vía `padGroupToMonday` — cada bloque
  de mes necesita su propia alineación semanal, no solo el rango completo) y `lib/formatters.ts` ampliado con
  `getColorForDistance` (8 umbrales fijos: sin actividad, 5k/10k/15k/22k/30k/42k/>42k) y `formatMonthLabel`.
  Layout final: rejilla CSS Grid por mes (7 columnas lunes-domingo, filas automáticas), agrupados en una
  cuadrícula de 4 meses por fila. Se añadió Prettier al proyecto (semi:false, singleQuote:true, tabWidth:2),
  aplicado en dos pasadas separadas para no mezclar commits de formato con el commit de la funcionalidad — buena
  práctica a mantener en adelante. **Sprint 2 (Épica B) con su primer hito cerrado.** Siguiente: decidir qué
  abordar a continuación (comparar entrenamientos US5, empezar Épica C de analítica, o revisar deuda técnica
  menor pendiente).
- 2026-07-30 — Incidente de git: `git checkout main` estando en `feature/heatmap-component` con cambios sin
  commitear (el filtro por año) dejó `App.tsx` en conflicto sin marcas visibles (con una línea perdida,
  `<HeatmapCalendar />` sin pintar) y revirtió/borró silenciosamente otros 9 archivos sin cambios locales propios
  que solo existían en esa rama (`HeatmapCalendar.tsx`, `useHeatmap.ts`, `dateRange.ts`, `.prettierrc.json`,
  `formatters.ts`, `activities.ts`, `types/activity.ts`, `package.json`, `pnpm-lock.yaml`). Nada se perdió de
  verdad (todo seguía commiteado en la rama), pero costó diagnosticar porque `git status` no deja claro qué se
  ha revertido sin cambios locales de por medio. Recuperado restaurando cada archivo con
  `git show <rama>:<archivo> > <archivo>`. Lección: no cambiar de rama con trabajo sin commitear cuando las
  ramas han divergido bastante — mejor `git stash` o un commit "WIP" antes del checkout.
- 2026-07-31 — **T2.2 (filtro por año) completada y desplegada.** `YearSelect` extraído como componente
  presentacional puro; `getAvailableYears`/`filterActivitiesByYear` en `lib/yearFilter.ts`. El heatmap pasó de
  "últimos 365 días" a "año calendario completo" (`generateDateRange(year)`, 1 ene-31 dic) — con esto el relleno
  global a lunes que tenía la función se volvió redundante (y causaba un grupo fantasma de diciembre del año
  anterior al agrupar por mes) porque `padGroupToMonday` ya alinea cada mes por separado; se quitó. Bug real
  cazado gracias a un aviso de `oxlint` que se había descartado como menor: el `useMemo` de `cells` en
  `HeatmapCalendar` no tenía `days` en sus dependencias, así que al cambiar de año seguía devolviendo la rejilla
  vieja (closure obsoleto) — el aviso de "exhaustive-deps" señalaba exactamente esto. Lección: los avisos de
  dependencias de hooks casi nunca son solo estilo, casi siempre apuntan a un bug de estado obsoleto real.
  Se añadió leyenda de color al heatmap (reutilizando `COLOR_THRESHOLDS`, exportado para la ocasión) y se
  configuró formato automático al guardar en el editor (`.vscode/settings.json` + `.prettierrc.json`) para no
  depender de acordarse de ejecutar `pnpm format` a mano. Segundo incidente de git en la sesión: mientras se
  preparaban los commits, `feature/heatmap-component` (la rama con la versión más antigua del heatmap) se
  mergeó en `main` como PR #17 — al traer `main` a la rama de hoy, conflicto real en 4 archivos
  (`App.tsx`, `HeatmapCalendar.tsx`, `dateRange.ts`, `formatters.ts`) entre la versión antigua y la evolucionada;
  resuelto a favor de esta rama en los cuatro casos por ser superset estricto. Verificado end-to-end en
  producción. **Sprint 2 con dos hitos cerrados (heatmap + filtro por año).** Siguiente: decidir próximo bloque
  de trabajo — US5 (comparar entrenamientos), Épica C (analítica), o deuda técnica menor pendiente (el `{status}`
  roto en `App.tsx`, el `REDIRECT_URI` de OAuth hardcodeado a producción, los avisos de `exhaustive-deps`
  restantes en `App.tsx`).
- 2026-08-01 — **Deuda técnica menor cerrada y desplegada.** `{status}` ya no existía (se perdió sin querer en
  alguna reescritura anterior de `App.tsx`, nadie lo notó hasta ahora). `REDIRECT_URI` movido de constante
  hardcodeada en `strava.py` a `settings.redirect_uri` (con valor por defecto) — bug real cazado en el propio
  cambio: el valor por defecto nuevo apuntaba a `/strava/callback` en vez de `/auth/strava/callback` (la ruta
  real del router), se habría roto el login de Strava en producción de haber quedado así. Cadena de
  `exhaustive-deps` resuelta de principio a fin, con lección repetida en cada eslabón: `refetch` no estabilizado
  → riesgo de bucle si se añade a un array de dependencias sin más (resuelto envolviendo `fetchActivities` en
  `useCallback` dentro de `useActivities`); `distanceByDate` reconstruido con `new Map(...)` en cada render de
  `HeatmapCalendar` rompía la memoización de `cells` aunque sus propias dependencias parecieran correctas
  (resuelto memoizando también `distanceByDate` con `useMemo`). `tsc` y `oxlint` limpios de avisos. Decisión de
  próximo bloque: Épica C, US7 (carga de entrenamiento), en vez de US5 o Coros — es la única épica sin empezar y
  la que más conecta con el objetivo de aprendizaje de Big Data/IA. Versión inicial acotada a propósito, sin
  pulsaciones (no se sincronizan todavía): ACWR (Acute:Chronic Workload Ratio) usando distancia o tiempo como
  proxy de carga, comparando los últimos 7 días contra la media de las últimas 4 semanas — versión simplificada
  de lo que hace el "Fitness & Freshness" de Strava. Se aprovechará para introducir tests por primera vez, sobre
  la fórmula de carga (lógica determinista, buen primer caso de uso para tests unitarios). Siguiente: diseñar
  US7 en detalle antes de escribir nada.
- 2026-08-03 — **T3.1 (ACWR) completada y desplegada — Sprint 3 con su primer hito cerrado.** Decisión de diseño:
  a petición expresa, se implementó directamente la versión completa (media móvil exponencial/EWMA, como el
  modelo original de Bannister) en vez de empezar por una media simple — a diferencia del episodio de las
  pulsaciones/percentiles, aquí no se consideró sobre-alcance porque no arrastraba dato nuevo ni arquitectura
  nueva, solo una fórmula más rica dentro de la misma función ya acordada. `calculate_acwr` en
  `services/training_load.py`, con `pytest` desde el principio (primer test de lógica de negocio del proyecto) —
  caso de test exacto sin redondeos: carga constante ⇒ EWMA se mantiene exactamente igual ⇒ `ratio == 1.0`.
  Sesión de depuración larga en el endpoint: import con prefijo `backend.` de más (no existe como paquete
  importable, corregido a `app.`), campo de respuesta devuelto sin la fecha (síntoma: error de validación de
  Pydantic, "field required"), errata `reatio`/`ratio` repetida en ambas direcciones (schema y constructor).
  Bug de rendimiento real ya en producción, encontrado con ayuda de un Chromium headless (instalado ex profeso
  para depurar, ya que `curl` no reproduce restricciones de CORS del navegador y el fallo no daba ningún error
  visible, solo una gráfica en blanco): el endpoint tardaba 10s porque la actividad corrupta con fecha de 1970
  (ya detectada hace días, nunca filtrada) extendía el rango de días a recorrer de ~2 años a ~56, y dentro de
  ese bucle se hacía una búsqueda lineal sobre ~295 filas en cada uno de los ~20.500 días — más de 6 millones de
  comparaciones. Arreglado con dos cambios: excluir actividades anteriores al año 2000 en el filtro de la query,
  y sustituir la búsqueda lineal por un diccionario (mismo patrón del `Map` ya usado en el heatmap del
  frontend). De 10s a 0.7s en producción, verificado visualmente con capturas de pantalla. Idea futura sin
  planificar: `TrainingLoadChart` muestra los 12 años completos de histórico sin filtrar por año como sí hacen
  las otras dos gráficas — difícil de leer punto a punto a esa escala. Siguiente: decidir próximo bloque de
  trabajo (US5, seguir en Épica C con clasificación de sesiones/pulsaciones ahora que hay más contexto, filtro
  de año para esta gráfica, o Coros).
- 2026-12-10 — **La Raspberry Pi ya no existe: planificado el Sprint 4 (migración a la nube).** Destino: Vercel
  (dos proyectos, `frontend/` y `backend/` con FastAPI como Vercel Function) + Neon (Postgres) + GitHub Actions
  (migraciones antes del deploy y sync nocturno programado). Los datos de la Pi se pierden: hay que reconectar
  Strava por OAuth y recargar el histórico con un script desde el Mac. Decisiones: proteger `POST /strava/sync`
  con un secreto y quitar el auto-sync del frontend (la API pasa a ser pública en internet, ya no solo LAN);
  backend desplegado por CLI desde Actions para garantizar migración → deploy (sin auto-deploy por Git); región
  Frankfurt para Neon y Vercel. Hallazgos de la documentación: Vercel Hobby limita cada petición a 300 s; Neon
  recomienda la cadena directa (sin `-pooler`) para migraciones y la pooled para la app; psycopg 3 necesita
  `prepare_threshold=None` detrás de PgBouncer en modo transacción. Backend migra de `requirements.txt` a uv.
  Siguiente: T4.0 (retirar el `cd.yml` de la Pi).
