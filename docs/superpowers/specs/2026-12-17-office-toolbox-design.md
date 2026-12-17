# Office Toolbox — Design

Date: 2026-12-17 · Status: draft for approval · Working name: "office-toolbox" (final name still open)

## Intent and why

A free, open-source, **self-hosted web toolbox for office work**, focused on Brazilian users. A company runs it on its own server with `docker compose up`, and everyone in the office uses it from the browser. Files never leave the company.

The main purpose is a **portfolio piece** aimed at tech companies and recruiters. It must show analytical thinking in system design, code quality, and full integration of front-end, back-end, database, background processing, Docker and CI/CD. Each tool must be genuinely useful (not a toy), and the platform must make adding new tools cheap, because more tools will come over time.

## Goals (first release)

1. The platform: web UI, API, background workers, database, Docker Compose setup, CI/CD, and a plug-in structure for tools.
2. Tool 1 — **"Encolhe pra caber"** (shrink to fit): the user uploads a file, picks where it is going (e.g. gov.br, e-mail, WhatsApp, or a custom size limit), and gets the file compressed to just under that limit with the least quality loss possible.
3. Tool 2 — **"Calculadora de prazos"** (deadline calculator): the user enters a start date, a number of days, business or calendar days, a state (UF) and optionally a city. The tool returns the final date and lists every holiday and weekend it skipped.
4. A public demo that recruiters can open without installing anything.
5. A README that sells the project: GIFs of each tool, an architecture diagram, how to run it, and the design decisions.

## Non-goals (for now)

- A desktop installer. It may come later by wrapping the same UI.
- A multi-tenant SaaS with sign-up, billing or plans.
- A mobile app.
- Video compression (it may come in a later version of tool 1).

## Anti-goals (failure even if it works)

- **Architecture that looks artificial**, such as microservices or queues used only to show them off. Every piece must have a reason a reviewer would accept: the queue exists because compression is slow, Postgres because there is state worth keeping.
- **Anything that costs money** to build, run locally or host the demo (user rule: zero cost; flag any risk of charges before adopting it).
- **Uploaded files that stay around.** They are deleted automatically after processing.
- Tools that give a wrong answer silently. Tool 1 says plainly when the target size cannot be reached, and tool 2 shows which holidays it used, so the user can check the result.

## Constraints

- Zero cost (see above).
- UI text in Brazilian Portuguese; code, comments, README and docs in English (same convention as the user's Glaux project).
- Runs on a normal machine with Docker. No GPU required.
- Everything open source, with licenses compatible with publishing on GitHub (check Ghostscript's AGPL before choosing it; see "Left to the builder").

## Approaches considered

- **A) Desktop app (Tauri/Electron)**: closest to the original "installer" idea, works offline and keeps data private. Rejected because back-end, database and Docker would be weak or artificial, and those are exactly what the portfolio must show.
- **B) Self-hosted web app in Docker** — **chosen by the user.** It uses front-end, API, a queue with workers, a database, Docker and CI/CD naturally, keeps files inside the company, and allows a public demo that needs no install. Trade-off: no more "two-click install" for non-technical people; they are no longer the main audience.
- **C) Both, with a shared core**: the most complete, but it doubles the work before anything ships. Rejected for now; the desktop wrapper can come later on top of B.

## Architecture (Claude's calls, open to correction)

Stack chosen to match the user's experience (React + TypeScript in port-manager, Python in Glaux) and so that local AI tools from Glaux (faster-whisper) can be reused later.

- **Front-end**: React + TypeScript + Vite single-page app, served by Nginx in its own container. One page per tool, plus a home page listing the tools.
- **API**: Python + FastAPI. It receives uploads, validates them, creates jobs and answers quick requests directly (the deadline calculator needs no queue).
- **Background workers**: Celery with Redis as the broker, for slow work (compression). The UI shows job progress by polling or Server-Sent Events.
- **Database**: PostgreSQL, accessed with SQLAlchemy and Alembic migrations. It stores the job history (status, sizes before and after, duration, errors; not file contents), state holidays (seeded), city holidays registered by each installation, and settings.
- **File storage**: a shared Docker volume between the API and the workers. Files are deleted after download or after a TTL (default 1 hour), with a periodic cleanup task.
- **Tool plug-ins**: each tool is a self-contained module. On the back-end it has its own router, schemas, services and tasks; on the front-end, its own route and a manifest (name, icon, description, category). A registry discovers the tools, so adding one does not touch the core. This structure is a key portfolio point and should be documented with an ADR.
- **Admin**: no login to use the tools. A small admin area (protected by a token set through an environment variable) lets the installation register city holidays and edit the destination presets.
- **Docker Compose**: `web`, `api`, `worker`, `db`, `redis`. One `docker compose up` runs everything, with healthchecks and a `.env.example`.

## Tool 1 — Shrink to fit

- **Input**: PDF or image (JPEG, PNG, WebP, HEIC). Max upload size configurable.
- **Destinations**: presets with a size limit (e.g. "gov.br — 2 MB", "E-mail — 25 MB", "WhatsApp") plus "custom limit". Presets live in the database and can be edited in the admin area, because the real limits vary by site.
- **Method**: search over quality parameters (resolution and quality per image; image downsampling and recompression inside PDFs) to land just below the target. Try lossless optimization first and use lossy steps only when needed.
- **Output**: the compressed file, its size before and after, and a clear message if the target could not be reached, with the smallest size achieved.
- **Tests**: fixture files of each type; assert the output is under the target, still opens, and the page count of PDFs is unchanged.

## Tool 2 — Deadline calculator

- **Inputs**: start date, number of days, business or calendar days, UF, optional city.
- **Rules**: the start day is excluded by default (the usual Brazilian rule for legal deadlines), with an option to include it. In business-day mode only business days count, so the final day is always a business day. In calendar-day mode every day counts, and if the final day falls on a non-business day it moves to the next business day (Brazilian practice).
- **Holidays**: national holidays computed in code, including movable ones from Easter (Carnival, Good Friday, Corpus Christi). Carnival and Corpus Christi are "ponto facultativo" and are a user option, on by default. State holidays come from a seeded dataset. City holidays are registered per installation in the admin area, since there is no complete free source for all 5,500+ cities.
- **Output**: final date, plus a list of the skipped days with the reason for each (weekend or holiday name).
- **Tests**: heavy unit tests with known cases (including Easter dates for many years and year-boundary cases), plus property-based tests (e.g. the result is never a non-business day in business-day mode).

## Quality and delivery

- **Back-end**: pytest, ruff, mypy. **Front-end**: Vitest, ESLint, Prettier. **End-to-end**: Playwright, covering one main flow per tool.
- **GitHub Actions**: lint and tests on every PR; build and publish Docker images to GitHub Container Registry (GHCR) on tagged releases; deploy the demo.
- A monorepo with `apps/web`, `apps/api` (API and worker share code), `docs/adr`, and `infra/`.
- README with GIFs, an architecture diagram, quick start, and links to the demo and the ADRs.

## Study journal (personal, never committed)

The user wants to learn from the build, not only get the result. Every step of the implementation is recorded and explained in `docs/study/`, which is listed in `.gitignore` from the very first commit and must never be committed.

- Written in **Brazilian Portuguese** (it is for the user's personal study; Claude's call).
- One file per implementation task, numbered in order (e.g. `docs/study/03-fila-com-celery.md`), plus `docs/study/README.md` as an index.
- Each file explains: what was done; why it was done that way and which alternatives were rejected; the concepts involved, explained from the ground up (e.g. what a message queue is, what a Docker healthcheck does); the key commands and code excerpts, explained line by line where it matters; how to verify it works; and links to official docs for going deeper.
- It is written as part of each task, in the same step as the code, so it never falls behind.

## Open decisions (not blocking the plan)

- **Demo hosting at zero cost.** It needs room for the API, a worker, Postgres and Redis. Candidates: Oracle Cloud Always Free (a strong free VM, but it asks for a credit card at sign-up), or splitting across free tiers (e.g. Neon for Postgres, a free Redis, a free container host that sleeps when idle). To decide with the user before the deploy step. The demo will have stricter limits (small files, rate limiting).
- **Final project name.**

## Left to the builder

- Exact libraries for compression (e.g. Pillow + pillow-heif for images; pikepdf and/or Ghostscript for PDFs). Check the license: Ghostscript is AGPL, which is acceptable for an open-source project but must be stated in the README.
- The source of the state holiday dataset (it must be checked against official sources and cited).
- Progress mechanism (polling or SSE), folder layout inside each app, UI component library, and the visual design (to be shown to the user before it is final).
