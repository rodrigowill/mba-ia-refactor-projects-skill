# Project Analysis Heuristics (Phase 1)

Use these technology-agnostic heuristics during **Phase 1** to accurately detect the project's stack, dependencies, business domain, database schema, endpoints, and current architectural organization.

## 1. Scope & Exclusions

Before reading files, list the repository tree while ignoring non-source directories and generated artifacts:
- **Ignore:** `.git/`, `.agents/`, `.claude/`, `.codex/`, `node_modules/`, `venv/`, `.venv/`, `__pycache__/`, `.pytest_cache/`, `dist/`, `build/`, `coverage/`, `*.db`, `*.sqlite`, `*.sqlite3`, `*.lock`, `package-lock.json`, `yarn.lock`, `poetry.lock`.
- Count **only application source files** (e.g., `.py`, `.js`, `.ts`, `.java`, `.go`, `.rb`, `.cs`, `.php`) and estimate total lines of code (`LOC`) accurately from those files.

## 2. Stack & Dependency Detection

Inspect root manifests and configuration files first:

| Manifest / Indicator | Language / Runtime | Common Frameworks to Look For |
|---|---|---|
| `requirements.txt`, `pyproject.toml`, `Pipfile`, `setup.py` | Python | Flask, FastAPI, Django, Tornado, Sanic; ORMs: SQLAlchemy, Flask-SQLAlchemy, Django ORM, Peewee |
| `package.json`, `tsconfig.json` | JavaScript / TypeScript (Node.js) | Express, Fastify, Koa, NestJS, Hapi; DB: sqlite3, pg, mysql2, prisma, sequelize, typeorm, mongoose |
| `pom.xml`, `build.gradle` | Java / Kotlin | Spring Boot, Quarkus, Micronaut |
| `go.mod` | Go | Gin, Echo, Fiber, net/http |
| `Gemfile` | Ruby | Rails, Sinatra |
| `composer.json` | PHP | Laravel, Symfony, Slim |

Extract **exact versions** of frameworks and key libraries directly from the manifest when available (e.g., `Flask 3.1.1`, `Express ^4.18.2`, `Flask-SQLAlchemy 3.1.1`).

## 3. Database & Data Model Detection

Identify how persistence works by scanning source files for:
- **Raw SQL drivers:** `sqlite3`, `psycopg2`, `mysql.connector`, `pg`, `mysql2`, `CREATE TABLE`, `SELECT `, `INSERT INTO`.
- **ORMs / ODMs:** `db.Model`, `Base`, `Schema`, `sequelize.define`, `prisma`, `Entity`.
- **Schema discovery:** List all database tables or collections found in migrations, `CREATE TABLE` statements, or ORM `__tablename__` / model definitions.

## 4. Domain & Endpoint Inventory

Read the routing/entry-point files to build a complete mental inventory (this is critical for **preserving backward compatibility** in Phase 3):
- **Domain:** Summarize the core business domain and main entities (e.g., *E-commerce API (products, users, orders)*, *Billing API (customers, invoices, payments)*, *Content API (articles, authors, tags)*).
- **Endpoints:** Record every HTTP method, route path, expected input shape (JSON body fields, query params, URL params), and response contract.

## 5. Architecture Classification

Classify the current codebase into one of the following maturity levels so Phase 3 adapts its refactoring strategy appropriately:

| Classification | Signals | Phase 3 Adaptation |
|---|---|---|
| **Monolithic / Flat** | All or almost all code in 1–5 files; routes, business logic, SQL, and config mixed together; God Classes or God Modules. | Full structural reorganization into clean MVC directories (`config/`, `models/`, `controllers/`, `views/` or `routes/`, `middlewares/`). |
| **Partially Layered** | Some folders exist (e.g., `models/`, `routes/`, `services/`, `utils/`), but layers are incomplete or violated (e.g., no `controllers/`, business logic & queries inside `routes/`, mixed domains in one route file, unused utilities). | Incremental MVC upgrade: preserve clean existing models/entry conventions where sensible, introduce missing layers (`controllers/`, `config/`, `middlewares/`), split mixed domains, remove dead code, and fix all audit findings. |
| **Layered with Violations** | Full MVC/layered directories exist, but contain security flaws, N+1 queries, deprecated APIs, or SOLID violations. | Targeted in-place architectural and code-quality refactoring while maintaining clean MVC boundaries. |

## 6. Phase 1 Output Format

Print the analysis summary strictly in this structure before moving to Phase 2:

```text
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <Language (and runtime/version if known)>
Framework:     <Framework and version>
Dependencies:  <Comma-separated key dependencies>
Domain:        <Concise domain description and core entities>
Architecture:  <Classification — concise explanation of current layout>
Source files:  <N> files analyzed (~<LOC> lines of code)
DB tables:     <Comma-separated table/model names, or "None detected">
Endpoints:     <Count> HTTP endpoints mapped
================================
```
