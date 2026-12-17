# Foundation + Deadline Calculator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the toolbox platform (monorepo, API with tool plug-in registry, Postgres, React shell, Docker Compose, CI) and ship its first tool, the deadline calculator, end to end.

**Architecture:** FastAPI app whose tools are sub-packages of `toolbox_api.tools`, each exporting a `TOOL` object discovered at startup and mounted under `/api/tools/{slug}` (admin routes under `/api/admin/{slug}`). Postgres stores regional (state/city) holidays; national holidays are computed in code. A React + Vite SPA served by Nginx lists the tools from `GET /api/tools` and has one page per tool.

**Tech Stack:** Python 3.13, FastAPI, SQLAlchemy 2, psycopg 3, Alembic, pydantic-settings, pytest, hypothesis, ruff, mypy · Node 22, React 19, TypeScript, Vite, React Router 7, Vitest, Testing Library, ESLint, Prettier, Playwright · PostgreSQL 17, Nginx, Docker Compose, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-17-office-toolbox-design.md`

**Progress (2026-12-17):** Tasks 1–9 done and pushed (last commit `cc014cb`), plus a review pass whose two fixes are in `cc014cb`. **Next: Task 10** (CI, ADRs, README). Deviations from this plan are listed in "Rulings made during execution" at the end of this file.

**Scope note:** the spec is split into three plans. This is plan 1. Plan 2: job infrastructure (Redis, Celery worker, file storage with TTL cleanup, progress) + "Encolhe pra caber". Plan 3: release (GHCR images, demo hosting — needs the user's hosting decision — README GIFs).

## Global Constraints

- Zero cost: no paid service, library or hosting. Flag anything that could charge before adopting it.
- UI text in Brazilian Portuguese; code, comments, README, ADRs and commit messages in English.
- `docs/study/` is gitignored from the first commit and **never committed**. Before every commit run `git status --short` and confirm nothing under `docs/study/` is staged.
- Every task ends with a study note `docs/study/NN-<slug>.md` in Brazilian Portuguese (NN = task number) and a line added to `docs/study/README.md`. Sections, in this order: `## O que foi feito`, `## Por que assim (e alternativas descartadas)`, `## Conceitos` (explained from the ground up), `## Código e comandos explicados`, `## Como verificar`, `## Para ir além` (official docs links).
- Commit messages end with the line `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Local commits only; creating the GitHub repo and pushing needs the user's go-ahead.
- No login to use tools. Admin endpoints require header `X-Admin-Token` equal to env `ADMIN_TOKEN`; if `ADMIN_TOKEN` is empty, admin endpoints return 503.
- Python package `toolbox_api` lives in `apps/api/src/toolbox_api`; API prefix `/api`.
- Test database URL from env `TEST_DATABASE_URL`, default `postgresql+psycopg://toolbox:toolbox@localhost:5432/toolbox_test`.

## Review Focus

1. A deadline that crosses into the next year (e.g. 30 business days from 2026-12-10) must use the next year's holidays → test in Task 4.
2. Start date on a weekend/holiday with `include_start=True` must not count that day → test in Task 4.
3. City names typed with different case/accents ("São Paulo", "sao paulo ") must match the same registered holidays → test in Task 5.
4. A regional holiday on 29/02 must not crash non-leap years → test in Task 5.
5. Bad input (days ≤ 0, days > 3650, unknown UF, malformed date) returns 422 with a message, never 500 → test in Task 6.

---

### Task 1: Repository and API skeleton with tool registry

**Files:**
- Create: `.gitignore`, `.env.example`, `README.md` (one paragraph + "work in progress"), `docs/study/README.md`
- Create: `apps/api/pyproject.toml`, `apps/api/src/toolbox_api/__init__.py`, `config.py`, `registry.py`, `main.py`, `tools/__init__.py`
- Test: `apps/api/tests/test_registry.py`, `apps/api/tests/fake_tools/__init__.py`, `apps/api/tests/fake_tools/echo/__init__.py`

**Interfaces:**
- Produces:
  - `config.Settings` (pydantic-settings, env-driven): `database_url: str`, `admin_token: str = ""`, `cors_origins: list[str] = []`; `get_settings() -> Settings` (lru_cached).
  - `registry.Tool` frozen dataclass: `slug: str`, `name: str`, `description: str`, `category: str`, `icon: str`, `router: APIRouter`, `admin_router: APIRouter | None = None`.
  - `registry.discover_tools(package: str = "toolbox_api.tools") -> list[Tool]`: imports every direct sub-package, collects its module attribute `TOOL`, sorted by `slug`; raises `ValueError` on duplicate slugs.
  - `main.create_app(tools: list[Tool] | None = None) -> FastAPI`: mounts each `tool.router` at `/api/tools/{slug}`, each `admin_router` at `/api/admin/{slug}`; `GET /api/tools` returns `[{slug, name, description, category, icon}]`; `GET /api/health` returns `{"status": "ok"}`. `app = create_app()` at module level.

- [ ] **Step 1:** `git init -b main` in `C:/Users/Luiz/Documents/02_Projects/office-toolbox`. Write `.gitignore` covering `docs/study/`, `.env`, `.venv/`, `__pycache__/`, `node_modules/`, `dist/`, `.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/`, `playwright-report/`, `test-results/`. Verify: `git check-ignore docs/study/README.md` prints the path.
- [ ] **Step 2:** `pyproject.toml` (hatchling, src layout) with runtime deps `fastapi`, `uvicorn[standard]`, `sqlalchemy>=2`, `psycopg[binary]>=3`, `alembic`, `pydantic-settings`, and dev extra `pytest`, `httpx`, `hypothesis`, `ruff`, `mypy`. Ruff: line length 100, rules `E,F,I,B,UP`. Mypy: `strict = true`. Create `apps/api/.venv` and `pip install -e ".[dev]"`.
- [ ] **Step 3: Write failing tests** in `test_registry.py`, using a fake package `tests.fake_tools` whose `echo` sub-package defines `TOOL` with slug `"echo"` and a router `GET /` returning `{"echo": true}`:
  - `test_discover_finds_tool`: `[t.slug for t in discover_tools("tests.fake_tools")] == ["echo"]`
  - `test_duplicate_slugs_rejected`: monkeypatch two tools with the same slug → `pytest.raises(ValueError)`
  - `test_tools_endpoint_lists_manifest`: `TestClient(create_app(discover_tools("tests.fake_tools"))).get("/api/tools").json() == [{"slug": "echo", "name": ..., "description": ..., "category": ..., "icon": ...}]` (no `router` key)
  - `test_tool_router_mounted`: `GET /api/tools/echo/` → `{"echo": True}`
  - `test_health`: `GET /api/health` → 200 `{"status": "ok"}`
- [ ] **Step 4:** Run `pytest apps/api/tests/test_registry.py -v` → FAIL (import errors).
- [ ] **Step 5:** Implement `config.py`, `registry.py`, `main.py` per Interfaces (discovery via `pkgutil.iter_modules` + `importlib.import_module`).
- [ ] **Step 6:** Run `pytest -v`, `ruff check .`, `ruff format --check .`, `mypy src` → all pass.
- [ ] **Step 7:** Study note `docs/study/01-esqueleto-e-registro.md` (cover: monorepo, venv, pyproject, FastAPI app factory, the plug-in registry idea, why discovery instead of a hard-coded list).
- [ ] **Step 8:** `git status --short` (no `docs/study/`), commit `chore: scaffold monorepo and API with tool registry`.

### Task 2: Database layer, regional holidays table, Compose for dev DB

**Files:**
- Create: `docker-compose.yml` (only `db` service for now: `postgres:17`, user/password/db `toolbox`, port 5432, named volume, `pg_isready` healthcheck), `infra/db/init/01-test-db.sql` (creates `toolbox_test`)
- Create: `apps/api/src/toolbox_api/db.py`, `apps/api/src/toolbox_api/tools/deadlines/__init__.py` (placeholder, no `TOOL` yet — registry must skip packages without `TOOL`), `tools/deadlines/models.py`
- Create: `apps/api/alembic.ini`, `apps/api/migrations/env.py`, `migrations/versions/0001_regional_holidays.py`
- Modify: `registry.py` (skip sub-packages without `TOOL`), `main.py` (health checks DB)
- Test: `apps/api/tests/conftest.py`, `apps/api/tests/test_db.py`

**Interfaces:**
- Produces:
  - `db.Base` (DeclarativeBase), `db.get_engine() -> Engine` (from settings, cached), `db.get_session() -> Iterator[Session]` (FastAPI dependency).
  - `models.RegionalHoliday`: table `regional_holidays`; `id: int` PK; `scope: str` (`"state"` | `"city"`, check constraint); `uf: str` (2 chars, uppercase); `city: str | None` (normalized, required when scope is city — check constraint); `month: int` (1–12); `day: int` (1–31); `year: int | None` (None = every year); `name: str`; `source: str | None`.
  - `conftest.py` fixtures: `engine` (session-scoped, `Base.metadata.drop_all` + `create_all` on `TEST_DATABASE_URL`), `session` (function-scoped, rolled back after each test), `client` (TestClient with `get_session` overridden to the test session).
  - `GET /api/health` returns `{"status": "ok", "database": "ok"}`, or 503 `{"status": "degraded", "database": "unavailable"}` when `SELECT 1` fails.

- [ ] **Step 1:** `docker compose up -d db`, wait for healthy.
- [ ] **Step 2: Write failing tests** in `test_db.py`:
  - `test_insert_and_read_state_holiday` (insert SP 9/7 "Revolução Constitucionalista", read back)
  - `test_city_scope_requires_city`: city scope with `city=None` → `IntegrityError` on flush
  - `test_health_reports_database`: `client.get("/api/health").json() == {"status": "ok", "database": "ok"}`
  - `test_health_degraded_when_db_down`: override `get_session` with one whose `execute` raises `OperationalError` → 503
- [ ] **Step 3:** Run → FAIL.
- [ ] **Step 4:** Implement `db.py`, `models.py`, registry skip, health check; set up Alembic (`env.py` reads `get_settings().database_url`, `target_metadata = Base.metadata`) and write migration `0001` matching the model.
- [ ] **Step 5:** Run tests → PASS. Run `DATABASE_URL=postgresql+psycopg://toolbox:toolbox@localhost:5432/toolbox alembic upgrade head` then `alembic downgrade base` then `upgrade head` → no errors.
- [ ] **Step 6:** Study note `02-banco-e-migracoes.md` (Postgres in Docker, volumes, healthcheck, ORM vs SQL, migrations and why not `create_all` in production, test isolation by rollback).
- [ ] **Step 7:** Commit `feat(api): add database layer and regional holidays table`.

### Task 3: National holiday rules

**Files:**
- Create: `apps/api/src/toolbox_api/tools/deadlines/holidays.py`
- Test: `apps/api/tests/deadlines/test_holidays.py`

**Interfaces:**
- Produces:
  - `easter_sunday(year: int) -> date` (anonymous Gregorian algorithm).
  - `national_holidays(year: int, include_optional: bool) -> dict[date, str]`. Fixed: 01/01 "Confraternização Universal", 21/04 "Tiradentes", 01/05 "Dia do Trabalho", 07/09 "Independência do Brasil", 12/10 "Nossa Senhora Aparecida", 02/11 "Finados", 15/11 "Proclamação da República", 25/12 "Natal"; 20/11 "Dia Nacional de Zumbi e da Consciência Negra" only for `year >= 2024` (Lei 14.759/2023). Movable: Easter − 2 "Sexta-feira Santa". Optional (only if `include_optional`): Easter − 48 "Carnaval (segunda-feira)", Easter − 47 "Carnaval (terça-feira)", Easter + 60 "Corpus Christi".

- [ ] **Step 1: Write failing tests:**
  - `test_easter_known_years`: parametrize `(2024, date(2024,3,31)), (2025, date(2025,4,20)), (2026, date(2026,4,5)), (2027, date(2027,3,28)), (2038, date(2038,4,25))`
  - `test_easter_always_sunday`: hypothesis `years 1900–2200` → `weekday() == 6`
  - `test_2026_with_optional`: contains `date(2026,2,16)`, `date(2026,2,17)`, `date(2026,4,3)`, `date(2026,6,4)`, `date(2026,11,20)`; `len == 13`
  - `test_without_optional_excludes_carnival_and_corpus`: 2026 without optional has `len == 10` and none of the three optional dates
  - `test_consciencia_negra_only_from_2024`: `date(2023,11,20) not in national_holidays(2023, True)`; `date(2024,11,20) in national_holidays(2024, True)`
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Run → PASS, plus ruff and mypy.
- [ ] **Step 5:** Study note `03-feriados-nacionais.md` (fixed vs movable holidays, the Easter algorithm explained step by step, "ponto facultativo", property-based testing with hypothesis).
- [ ] **Step 6:** Commit `feat(deadlines): compute national holidays`.

### Task 4: Deadline calculator

**Files:**
- Create: `apps/api/src/toolbox_api/tools/deadlines/calculator.py`
- Test: `apps/api/tests/deadlines/test_calculator.py`

**Interfaces:**
- Consumes: nothing from other tasks (holidays are injected).
- Produces:
  - `SkippedDay` frozen dataclass: `day: date`, `reason: str` (`"Sábado"`, `"Domingo"`, or the holiday name).
  - `DeadlineResult` frozen dataclass: `end_date: date`, `skipped: list[SkippedDay]` (chronological).
  - `compute_deadline(start: date, days: int, mode: Literal["business", "calendar"], holidays_for_year: Callable[[int], Mapping[date, str]], include_start: bool = False) -> DeadlineResult`. Raises `ValueError` if `days < 1`.

Rules (spec, with one fix: the spec says the roll-forward applies "in business-day mode", where it can never trigger; it is applied in calendar mode, which is the Brazilian practice — note this in the spec):
- Counting starts on `start` if `include_start`, otherwise on `start + 1 day`.
- Business mode: only business days (not Saturday/Sunday, not in `holidays_for_year(d.year)`) count; every non-business day passed over before reaching the end goes into `skipped`.
- Calendar mode: every day counts; if the end day is not a business day, move forward to the next business day, and the days moved over go into `skipped`.
- `holidays_for_year` is called lazily, once per year touched.

- [ ] **Step 1: Write failing tests** (holiday stub: `{date(2026,4,3): "Sexta-feira Santa", date(2026,4,21): "Tiradentes", date(2026,12,25): "Natal", date(2027,1,1): "Confraternização Universal"}`):
  - `test_business_days_skip_weekend`: start Fri 2026-03-06, 5 business days → `2026-03-13`; skipped = Sat 07, Sun 08
  - `test_business_days_skip_holiday`: start Wed 2026-04-01, 3 → `2026-04-07`; skipped contains `(2026-04-03, "Sexta-feira Santa")`
  - `test_include_start_counts_start_day`: start Mon 2026-03-09, 1, include_start → `2026-03-09`
  - `test_include_start_on_weekend_does_not_count` (Review Focus 2): start Sat 2026-03-07, 1, include_start → `2026-03-09`
  - `test_calendar_mode_rolls_forward`: start 2026-03-04, 3 calendar days → ends Sat 07 → `2026-03-09`; skipped = 07, 08
  - `test_crosses_year_boundary` (Review Focus 1): start Wed 2026-12-23, 6 business days → `2027-01-04` (skips 25/12, 26–27, 01/01, 02–03); assert stub was called with 2027
  - `test_days_must_be_positive`: `days=0` → `ValueError`
  - `test_business_result_is_always_business_day`: hypothesis over start dates in 2025–2027, days 1–60 → end date is not weekend and not in stub
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement (simple day-by-day loop; deadlines are capped at 3650 days by the API). **Step 4:** Run → PASS; ruff, mypy.
- [ ] **Step 5:** Fix the roll-forward sentence in the spec's "Tool 2" section to say calendar mode.
- [ ] **Step 6:** Study note `04-calculadora-de-prazos.md` (the counting rules with worked examples, dependency injection of holidays and why it makes the logic testable without a database, laziness).
- [ ] **Step 7:** Commit `feat(deadlines): add deadline calculator`.

### Task 5: Regional holidays: repository, seed data, holiday map

**Files:**
- Create: `tools/deadlines/repository.py`, `tools/deadlines/text.py`, `tools/deadlines/data/state_holidays.csv`, `tools/deadlines/seed.py`, `migrations/versions/0002_seed_state_holidays.py`
- Test: `apps/api/tests/deadlines/test_repository.py`, `tests/deadlines/test_seed_data.py`

**Interfaces:**
- Consumes: `RegionalHoliday`, `get_session`, `national_holidays`.
- Produces:
  - `text.normalize_city(name: str) -> str`: strip, collapse spaces, lowercase, remove accents (`unicodedata` NFKD).
  - `repository.UFS: frozenset[str]` (the 27 UFs).
  - `repository.list_regional(session, uf: str, city: str | None) -> list[RegionalHoliday]` (state holidays of `uf` + city holidays of normalized `city`).
  - `repository.add_city_holiday(session, uf: str, city: str, month: int, day: int, name: str, year: int | None) -> RegionalHoliday` (stores normalized city; raises `ValueError` for an invalid UF or impossible day/month, e.g. 31/04; 29/02 allowed).
  - `repository.delete_holiday(session, holiday_id: int) -> bool` (only city holidays; returns False if not found or state scope).
  - `repository.holidays_for_year_factory(session, uf: str, city: str | None, include_optional: bool) -> Callable[[int], dict[date, str]]`: merges national + regional for a year; regional entries with `year` set apply only that year; 29/02 skipped in non-leap years; regional rows loaded once.
  - `seed.load_state_holidays() -> list[dict[str, str | int]]` reading the CSV (columns `uf,month,day,name,source`).
  - Migration `0002` inserts the CSV rows as `scope="state"`.

- [ ] **Step 1: Research and fill `state_holidays.csv`** with the fixed-date state holidays of all 27 UFs, one row each, the `source` column citing the state law or official page. Only include holidays you can verify against an official source; list any UF you could not verify in the study note and the PR summary for the user to check.
- [ ] **Step 2: Write failing tests:**
  - `test_normalize_city`: `normalize_city("  São   Paulo ") == normalize_city("sao paulo") == "sao paulo"`
  - `test_city_lookup_ignores_case_and_accents` (Review Focus 3): add Campinas holiday as "Campinas"; `list_regional(session, "SP", "CAMPINAS ")` includes it
  - `test_feb_29_skipped_in_non_leap_year` (Review Focus 4): city holiday 29/02; factory for 2027 has no Feb 29 and does not raise; for 2028 it contains `date(2028,2,29)`
  - `test_year_specific_holiday_only_that_year`
  - `test_invalid_day_rejected`: 31/04 → `ValueError`; UF `"XX"` → `ValueError`
  - `test_cannot_delete_state_holiday`
  - `test_seed_csv_valid`: every row has a UF in `UFS`, a valid month/day, non-empty name and source; no duplicate `(uf, month, day)`
- [ ] **Step 3:** Run → FAIL. **Step 4:** Implement. **Step 5:** Run → PASS; `alembic upgrade head` on the dev DB loads the seed; ruff, mypy.
- [ ] **Step 6:** Study note `05-feriados-regionais.md` (repository pattern, data migrations, text normalization/Unicode, closures as the `holidays_for_year` factory).
- [ ] **Step 7:** Commit `feat(deadlines): add regional holidays and state seed data`.

### Task 6: Deadline API and admin endpoints

**Files:**
- Create: `apps/api/src/toolbox_api/admin_auth.py`, `tools/deadlines/schemas.py`, `tools/deadlines/router.py`
- Modify: `tools/deadlines/__init__.py` (define `TOOL`: slug `"prazos"`, name `"Calculadora de prazos"`, description `"Descubra a data final de um prazo em dias úteis ou corridos, considerando feriados."`, category `"Datas"`, icon `"calendar"`)
- Test: `apps/api/tests/deadlines/test_api.py`

**Interfaces:**
- Consumes: `compute_deadline`, `holidays_for_year_factory`, repository functions, `get_session`, `get_settings`.
- Produces (HTTP, JSON, dates ISO `YYYY-MM-DD`):
  - `POST /api/tools/prazos/calculate` body `{start_date, days (1–3650), mode ("business"|"calendar"), uf (one of UFS, case-insensitive), city?: str, include_start = false, include_optional = true}` → `{end_date, skipped: [{date, reason}]}`.
  - `GET /api/admin/prazos/holidays?uf=&city=` → `[{id, scope, uf, city, month, day, year, name}]`.
  - `POST /api/admin/prazos/holidays` body `{uf, city, month, day, year?, name}` → 201 with the created holiday.
  - `DELETE /api/admin/prazos/holidays/{id}` → 204, or 404.
  - `admin_auth.require_admin` dependency: 503 `{"detail": "Admin desativado"}` if `ADMIN_TOKEN` empty; 401 if header missing or wrong (compare with `secrets.compare_digest`).

- [ ] **Step 1: Write failing tests:**
  - `test_calculate_business`: SP, start Wed 2026-07-08, 1 business day → `end_date == "2026-07-10"` and skipped includes 2026-07-09 "Revolução Constitucionalista" (requires that seed row; insert it in the test if needed)
  - `test_calculate_with_city_holiday`
  - `test_invalid_inputs_return_422` (Review Focus 5): parametrize `days=0`, `days=3651`, `uf="XX"`, `start_date="2026-13-01"` → 422 with `detail`
  - `test_tools_list_includes_prazos`
  - `test_admin_requires_token`: no header → 401; wrong → 401; `ADMIN_TOKEN=""` → 503
  - `test_admin_add_list_delete_city_holiday`
  - `test_admin_delete_missing_returns_404`
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Run full suite → PASS; ruff, mypy.
- [ ] **Step 5:** Run the API locally (`uvicorn toolbox_api.main:app --reload`) and check `/docs` shows the endpoints.
- [ ] **Step 6:** Study note `06-api-de-prazos.md` (Pydantic validation and why bad input becomes 422, dependency injection in FastAPI, timing-safe token comparison, OpenAPI docs).
- [ ] **Step 7:** Commit `feat(deadlines): expose deadline and admin endpoints`.

### Task 7: Web shell

**Files:**
- Create: `apps/web/` via Vite React-TS template; `src/api/client.ts`, `src/tools/registry.ts`, `src/pages/HomePage.tsx`, `src/App.tsx`, `src/styles.css`; ESLint + Prettier config; `vite.config.ts` with dev proxy `/api → http://localhost:8000`
- Test: `apps/web/src/pages/HomePage.test.tsx`

**Interfaces:**
- Produces:
  - `api/client.ts`: `type ToolManifest = {slug: string; name: string; description: string; category: string; icon: string}`; `class ApiError extends Error {status: number}`; `apiGet<T>(path: string, init?: RequestInit): Promise<T>`, `apiSend<T>(method: "POST" | "DELETE", path: string, body?: unknown, headers?: Record<string, string>): Promise<T>` — non-2xx throws `ApiError` with the server's `detail` (or a generic Portuguese message).
  - `tools/registry.ts`: `toolPages: Record<string, React.LazyExoticComponent<React.ComponentType>>` keyed by slug.
  - Routes: `/` home, `/ferramentas/:slug` (renders `toolPages[slug]` or "Ferramenta não encontrada"), `/admin`.
  - Home lists tools from `GET /api/tools` grouped by category, linking only tools that exist in `toolPages`.

- [ ] **Step 1:** Scaffold and install deps (react-router, vitest, @testing-library/react, @testing-library/user-event, jsdom, eslint, prettier).
- [ ] **Step 2: Write failing tests:** `renders tools grouped by category` (mock fetch returning two tools in two categories → both category headings and links visible); `shows error message when API fails` (fetch rejects → "Não foi possível carregar as ferramentas").
- [ ] **Step 3:** Run `npm test` → FAIL. **Step 4:** Implement. **Step 5:** `npm test`, `npm run lint`, `npx tsc --noEmit`, `npm run build` → pass.
- [ ] **Step 6:** Study note `07-frontend-base.md` (SPA, Vite, routing, lazy loading per tool, dev proxy and CORS, testing components with mocked fetch).
- [ ] **Step 7:** Commit `feat(web): add app shell and tool listing`.

### Task 8: Deadline page and admin page

**Files:**
- Create: `apps/web/src/tools/prazos/PrazosPage.tsx`, `src/pages/AdminPage.tsx`, `src/tools/prazos/ufs.ts`
- Modify: `src/tools/registry.ts` (register `prazos`)
- Test: `src/tools/prazos/PrazosPage.test.tsx`, `src/pages/AdminPage.test.tsx`

**Interfaces:**
- Consumes: `apiGet`, `apiSend`, `ApiError`, `toolPages`, the Task 6 endpoints.
- Produces: `PrazosPage` (form: data inicial, quantidade de dias, dias úteis/corridos, UF select, cidade optional, "contar o dia inicial" checkbox off, "considerar Carnaval e Corpus Christi" checkbox on; result shows the final date as `dd/mm/aaaa` with weekday and a list "Dias pulados" with each date and reason). `AdminPage` (token field kept in `sessionStorage` key `adminToken`; list, add and delete city holidays for a chosen UF/city).

- [ ] **Step 1: Write failing tests:** `submits form and shows result` (mock POST → shows "10/07/2026" and "Revolução Constitucionalista"); `shows server validation message` (mock 422 with detail → message visible); `admin asks for token on 401`; `admin adds holiday and refreshes list`.
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Tests, lint, typecheck, build → pass.
- [ ] **Step 5:** Run API + `npm run dev`; calculate a real deadline in the browser and add/delete a city holiday. Show the user the screens before polishing the visual design (spec: visual design is shown to the user before it is final).
- [ ] **Step 6:** Study note `08-telas-de-prazos-e-admin.md` (controlled forms, loading/error states, date formatting with `Intl`, why the token lives in sessionStorage and its limits).
- [ ] **Step 7:** Commit `feat(web): add deadline calculator and admin pages`.

### Task 9: Full Docker Compose and end-to-end test

**Files:**
- Create: `apps/api/Dockerfile` (python:3.13-slim, non-root user, entrypoint runs `alembic upgrade head` then `uvicorn ... --host 0.0.0.0 --port 8000`), `apps/web/Dockerfile` (multi-stage: node:22 build → nginx:alpine), `apps/web/nginx.conf` (SPA fallback to `index.html`, proxy `/api/` to `api:8000`), `.dockerignore` files
- Modify: `docker-compose.yml` (add `api` depending on healthy `db`, with healthcheck on `/api/health`; `web` on port 8080 depending on healthy `api`), `.env.example` (`POSTGRES_PASSWORD`, `DATABASE_URL`, `ADMIN_TOKEN`)
- Create: `e2e/package.json`, `e2e/playwright.config.ts` (baseURL `http://localhost:8080`), `e2e/tests/prazos.spec.ts`

**Interfaces:**
- Consumes: everything above.
- Produces: `docker compose up --build` serves the app at `http://localhost:8080`.

- [ ] **Step 1: Write the e2e test** `calculates a deadline end to end`: open `/`, click "Calculadora de prazos", fill start 08/07/2026, 1 business day, UF SP, submit → "10/07/2026" visible.
- [ ] **Step 2:** Write Dockerfiles, nginx config, Compose changes.
- [ ] **Step 3:** `docker compose up --build -d`; `docker compose ps` shows all services healthy.
- [ ] **Step 4:** `cd e2e && npx playwright install chromium && npx playwright test` → PASS.
- [ ] **Step 5:** `docker compose down` then `up -d` again → holidays still present (volume persists).
- [ ] **Step 6:** Study note `09-docker-compose.md` (images vs containers, multi-stage builds, non-root users, healthchecks and `depends_on`, reverse proxy with Nginx, volumes, e2e vs unit tests).
- [ ] **Step 7:** Commit `feat: run the full stack with Docker Compose and add e2e test`.

### Task 10: CI, ADR and README

**Files:**
- Create: `.github/workflows/ci.yml`, `docs/adr/0001-tool-plugin-architecture.md`, `docs/adr/0002-national-holidays-in-code.md`
- Modify: `README.md`

**Interfaces:**
- Produces: CI with three jobs on push and pull request to `main`:
  - `api`: Postgres 17 service, `pip install -e ".[dev]"`, ruff check + format check, mypy, `alembic upgrade head`, pytest.
  - `web`: `npm ci`, lint, typecheck, test, build.
  - `e2e` (needs both): `docker compose up --build -d`, wait for health, Playwright, upload report on failure.

- [ ] **Step 1:** Write the workflow. Validate locally with `npx --yes @action-validator/cli .github/workflows/ci.yml` (or `actionlint` if available).
- [ ] **Step 2:** ADR 0001 (context, decision, consequences of the plug-in registry), ADR 0002 (why national holidays are computed and regional ones stored).
- [ ] **Step 3:** README: what it is, screenshot placeholder for GIFs (plan 3), quick start (`cp .env.example .env && docker compose up --build`), architecture diagram (Mermaid), how to add a tool, how to run tests, license section.
- [ ] **Step 4:** Ask the user before creating the GitHub repository and pushing; after pushing, confirm the three CI jobs pass on GitHub.
- [ ] **Step 5:** Study note `10-ci-e-documentacao.md` (what CI is, job graph, service containers, ADRs and why companies use them).
- [ ] **Step 6:** Commit `ci: add GitHub Actions pipeline, ADRs and README`.

---

## Rulings made during execution

- Postgres host port is **55432** (5432 = a native Windows Postgres, 5433 = another project's container on the dev machine), bound to **127.0.0.1** only. `TEST_DATABASE_URL`/`DATABASE_URL` defaults follow.
- Test client dependency is `httpx2` (Starlette deprecates `httpx` in TestClient).
- `.gitattributes` forces LF line endings (shell scripts run in Linux containers).
- Deadline roll-forward applies to calendar-day mode; the spec was corrected.
- State holidays come from pt.wikipedia.org's compiled list (law cited per row), **not yet checked against official state sources**. Left out: pontos facultativos, SC (moved to Sunday), PR (revoked), GO (no defining law), BA São João (no law cited). Known limitations: ES Nossa Senhora da Penha (Easter + 8), RJ Carnival/Corpus Christi by state law, Acre's Tuesday–Thursday → Friday rule.
- On a date that is both national and regional, the national name wins.
- Front-end linter is **oxlint** (Vite template default) instead of ESLint; Prettier kept.
- Visual identity changed at the user's request before Task 8: dark `#222222` header/footer, orange accents, self-hosted Archivo font, styled tool cards with hover, intro text.
- The deadline page remembers the last state/city (localStorage); the admin token lives in sessionStorage.
- Web image uses `nginx-unprivileged` (non-root, port 8080); API image runs migrations in its entrypoint.

## Deferred minors (from the review)

- Duplicate city holidays can be added (no unique constraint).
- Nginx sends no security headers (X-Content-Type-Options, CSP/frame-ancestors).
- Admin list shows the city without accents (stored normalized).
- Schema validation errors (422 lists) show a generic message in the UI, not which field.
- Compose falls back to the password `toolbox` when `POSTGRES_PASSWORD` is unset.

