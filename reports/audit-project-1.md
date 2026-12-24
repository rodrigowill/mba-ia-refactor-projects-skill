```text
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python (Python 3.9.6 runtime)
Framework:     Flask 3.1.1
Dependencies:  flask==3.1.1, flask-cors==5.0.1, sqlite3 (stdlib)
Domain:        E-commerce REST API (produtos, usuarios, pedidos, itens_pedido, relatorios de vendas)
Architecture:  Monolithic / Flat — 4 root-level procedural Python modules (app.py, controllers.py, models.py, database.py) mixing routing, config, DB initialization, SQL queries, validation, business rules, and notifications without domain separation or MVC layering
Source files:  4 files analyzed (~780 lines of code)
DB tables:     produtos, usuarios, pedidos, itens_pedido
Endpoints:     19 HTTP endpoints mapped
================================
```

```text
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1
Files:   4 analyzed | ~780 lines of code
```

## Summary
CRITICAL: 4 | HIGH: 4 | MEDIUM: 3 | LOW: 3

## Findings

### [CRITICAL] AP-01: SQL Injection & Arbitrary Query Execution
- **File:** `models.py:28`, `models.py:47-68`, `models.py:92`, `models.py:110-112`, `models.py:127-130`, `models.py:141-167`, `models.py:175-194`, `models.py:221-225`, `models.py:283-302`, `app.py:47-77`
- **Description:**
  - Every dynamic SQL statement in `models.py` concatenates untrusted user input directly into SQL strings (`+`), including authentication (`SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'` at `models.py:110-112`), product search (`LIKE '%" + termo + "%'` and `categoria = '" + categoria + "'"` at `models.py:293-302`), CRUD inserts/updates/deletes (`models.py:28, 47-68, 92, 127-130, 141-167, 283-285`), and order lookups (`models.py:175, 190, 194, 221, 225`).
  - `POST /admin/query` (`app.py:59-77`) executes arbitrary raw SQL from the HTTP request body (`cursor.execute(query)`) without authentication or restrictions.
  - `POST /admin/reset-db` (`app.py:47-57`) wipes all four database tables (`DELETE FROM itens_pedido/pedidos/produtos/usuarios`) without authentication or authorization.
- **Impact:** Any unauthenticated attacker can bypass login, exfiltrate all user/order records, modify prices/roles, or destroy the entire database.
- **Recommendation:** Parameterize 100% of SQL queries using `?` placeholders in dedicated Model classes. Disable `POST /admin/query` (return `403`/`410` explaining arbitrary SQL execution is disabled) and protect `POST /admin/reset-db` with admin authentication (and/or restrict it to non-production environments) delegated cleanly through Controller -> Model.

### [CRITICAL] AP-02: Hardcoded Credentials & Sensitive Data Exposure
- **File:** `app.py:7`, `controllers.py:285-290`, `database.py:75-79`, `models.py:82`, `models.py:99`
- **Description:**
  - `SECRET_KEY` is hardcoded as `"minha-chave-super-secreta-123"` in `app.py:7` and duplicated/leaked in the public `GET /health` response at `controllers.py:289`, alongside internal metadata (`"ambiente": "producao"`, `"db_path": "loja.db"`, `"debug": True` at `controllers.py:285-288`).
  - `get_todos_usuarios()` (`models.py:82`) and `get_usuario_por_id()` (`models.py:99`) include `"senha": row["senha"]` in the JSON responses for `GET /usuarios` and `GET /usuarios/<id>`.
  - Seed credentials (`"admin123"`, `"123456"`, `"senha123"`) are stored as plaintext in `database.py:75-79`.
- **Impact:** Complete credential compromise of all users (including admin), exposure of application signing keys, and LGPD/security compliance violations.
- **Recommendation:** Move `SECRET_KEY` and runtime settings to `config/settings.py` loaded from environment variables (with a runtime-generated random fallback for dev). Strip `secret_key`, `db_path`, `debug`, and internal environment flags from `/health`. Never project or serialize `senha` in user responses.

### [CRITICAL] AP-03: God Class / God Module
- **File:** `models.py:1-314`, `controllers.py:1-292`
- **Description:**
  - `models.py` (314 LOC) packs four unrelated business domains (`produtos`, `usuarios`/auth, `pedidos`/`itens_pedido`, `relatorios`), raw SQL execution, transaction logic, discount calculations, and dictionary serialization into a single flat file.
  - `controllers.py` (292 LOC) mixes HTTP parsing, validation, orchestration, notification side effects, direct database health checks, and error handling for all domains in one flat file.
- **Impact:** Violates Single Responsibility Principle, makes isolated unit testing impractical, and increases coupling and regression risk across unrelated features.
- **Recommendation:** Split into domain-focused MVC modules: `models/` (`produto_model.py`, `usuario_model.py`, `pedido_model.py`, `relatorio_model.py`, `health_model.py`), `controllers/` (`produto_controller.py`, `usuario_controller.py`, `pedido_controller.py`, `relatorio_controller.py`, `health_controller.py`, `admin_controller.py`), `routes/` (Flask Blueprints per domain), `config/`, and `middlewares/`.

### [CRITICAL] AP-04: Insecure Cryptography & Broken Authentication
- **File:** `database.py:75-79`, `models.py:106-132`, `controllers.py:165-183`, `app.py:47-77`
- **Description:**
  - Passwords are stored in plaintext in `usuarios.senha` (`database.py:75-79`, `models.py:127-130`) and verified via plaintext SQL equality (`models.py:110-112`) without salted key-stretching hashes.
  - `POST /login` (`controllers.py:165-183`) does not issue any cryptographically signed token, and administrative routes (`app.py:47-77`) have zero authentication/authorization enforcement.
- **Impact:** Any database read immediately compromises all user passwords; administrative actions can be invoked anonymously without proving identity.
- **Recommendation:** Hash all passwords (including seeded users) using `werkzeug.security.generate_password_hash` (scrypt/PBKDF2 with per-password random salt, bundled with Flask) and verify with `check_password_hash`. Issue a cryptographically signed token via `itsdangerous.URLSafeTimedSerializer` (bundled with Flask) on login and enforce an authentication/admin middleware on admin endpoints.

### [HIGH] AP-05: Fat Routes / Fat Controllers & Layer Violation
- **File:** `app.py:47-77`, `controllers.py:23-97`, `controllers.py:185-218`, `controllers.py:234-255`, `controllers.py:265-292`
- **Description:**
  - Entry-point routes `reset_database` (`app.py:47-57`) and `executar_query` (`app.py:59-77`) execute SQL directly on `get_db()`, bypassing both Controllers and Models.
  - `health_check` (`controllers.py:265-292`) imports `get_db()` and runs 4 raw SQL queries directly inside the controller instead of delegating to a Model.
  - `criar_produto`, `atualizar_produto`, `criar_pedido`, and `atualizar_status_pedido` mix HTTP parsing, inline domain validation, and notification side effects inside route handlers.
- **Impact:** Breaks MVC boundaries, prevents independent testing of business logic and persistence, and scatters SQL queries across all layers.
- **Recommendation:** Keep `app.py` and `routes/` strictly limited to Flask app factory and Blueprint route registration; delegate all persistence (including `/health` counts and admin operations) through Controller -> Model, and isolate validation into reusable validator modules.

### [HIGH] AP-06: Mutable Global State & Tight Coupling
- **File:** `database.py:4-10`, `database.py:55-86`, `models.py:1`
- **Description:**
  - `database.py` stores a single module-level mutable connection (`db_connection = None` at `database.py:4`) opened with `check_same_thread=False` (`database.py:10`) and shared across all concurrent request threads.
  - Schema creation and seed data insertion are tightly coupled into lazy `get_db()` initialization using a hardcoded `db_path = "loja.db"` (`database.py:5`).
- **Impact:** Race conditions and interleaved transactions/commits under concurrent HTTP requests; difficult to configure isolated databases for testing or different environments.
- **Recommendation:** Replace the global connection with per-request SQLite connections stored on Flask's `g` (closed via `@app.teardown_appcontext`) or short-lived context-managed connections configured from `config/settings.py`, and separate `init_db()` / seeding into explicit initialization functions called during app factory startup.

### [HIGH] AP-07: Callback Hell, Swallowed Exceptions & Missing Error Middleware
- **File:** `controllers.py:10-12`, `controllers.py:20-21`, `controllers.py:60-62`, `controllers.py:95-96`, `controllers.py:109-110`, `controllers.py:126-127`, `controllers.py:134-135`, `controllers.py:143-144`, `controllers.py:162-163`, `controllers.py:182-183`, `controllers.py:216-218`, `controllers.py:224-225`, `controllers.py:231-232`, `controllers.py:254-255`, `controllers.py:262-263`, `controllers.py:291-292`, `app.py:76-77`, `models.py:134-169`
- **Description:**
  - All 16 controller handlers and `executar_query` repeat boilerplate `try ... except Exception as e: return jsonify({"erro": str(e)}), 500` blocks with no centralized error-handling middleware. Most handlers silently swallow exceptions without logging them while leaking raw internal error strings (`str(e)`) directly to HTTP clients.
  - Multi-step order creation in `criar_pedido()` (`models.py:134-169`) has no transaction rollback handling on mid-operation failure.
- **Impact:** Leaks internal SQLite/Python diagnostics to attackers, hides root causes from server logs, turns client `400 BadRequest` errors into `500` responses, and risks partial database state on order failures.
- **Recommendation:** Implement centralized error middleware (`middlewares/error_handler.py`) with custom domain exceptions (`AppError`, `ValidationError`, `NotFoundError`, `UnauthorizedError`, `ConflictError`), preserving `HTTPException` status codes, logging unexpected exceptions with tracebacks, and returning safe generic messages on `500`. Wrap multi-step writes in explicit transactions with rollback.

### [HIGH] AP-08: Deprecated APIs & Unsafe Runtime Configuration
- **File:** `app.py:8-9`, `app.py:88`
- **Description:**
  - **Unsafe Runtime Configuration:** `app.config["DEBUG"] = True` (`app.py:8`) and `app.run(host="0.0.0.0", port=5000, debug=True)` (`app.py:88`) hardcode debug mode enabled and bind unconditionally to all interfaces (`0.0.0.0`). `CORS(app)` (`app.py:9`) allows unrestricted wildcard origins without environment configuration.
  - **Deprecated APIs:** No deprecated Flask 3.1 or Python stdlib APIs (e.g., `datetime.utcnow()`, `@app.before_first_request`, `flask.Markup`) were detected in the current source files.
- **Impact:** Running Flask with `debug=True` in production exposes the Werkzeug interactive debugger (remote code execution risk) and full stack traces; wildcard CORS allows arbitrary cross-origin requests.
- **Recommendation:** Default `DEBUG` to `False` and drive `DEBUG`, `HOST`, `PORT`, and `CORS_ORIGINS` from environment variables in `config/settings.py`.

### [MEDIUM] AP-09: N+1 Queries & Missing Referential Integrity
- **File:** `models.py:140-167`, `models.py:178-203`, `models.py:210-235`, `models.py:242-258`, `models.py:65-70`, `database.py:10`, `database.py:26-53`
- **Description:**
  - **Nested N+1 / N×M queries:** Both `get_pedidos_usuario()` (`models.py:178-203`) and `get_todos_pedidos()` (`models.py:210-235`) execute a `SELECT * FROM itens_pedido` per order inside `for row in rows:`, and then execute a `SELECT nome FROM produtos` per item inside a nested `for item in itens:` loop (`1 + N + N×M` queries).
  - **Redundant per-item loop queries:** `criar_pedido()` (`models.py:140-167`) queries `produtos` twice per item across two separate `for item in itens:` loops (`line 141` and `line 156`).
  - **Redundant report queries:** `relatorio_vendas()` (`models.py:242-258`) performs 5 separate scans of `pedidos` instead of a single conditional aggregation query.
  - **Missing referential integrity:** `PRAGMA foreign_keys = ON` is never executed (`database.py:10`); `pedidos` and `itens_pedido` lack `FOREIGN KEY` constraints (`database.py:36-53`); `usuarios.email` lacks a `UNIQUE` constraint (`database.py:29`); `deletar_produto()` (`models.py:65-70`) deletes products referenced by `itens_pedido` without integrity checks or cleanup, producing orphan items.
- **Impact:** Severe query amplification and latency degradation as orders grow, duplicate user emails, and orphaned order items when parent records are deleted.
- **Recommendation:** Replace nested order loops with a single `LEFT JOIN` (orders + `itens_pedido` + `produtos`), batch-fetch products with `IN (...)` in `criar_pedido` and use `executemany` for item inserts, consolidate `relatorio_vendas` into one SQL aggregation query, enable `PRAGMA foreign_keys = ON`, add explicit `FOREIGN KEY` + `UNIQUE` + `NOT NULL` DDL constraints, and handle dependent records safely on deletion.

### [MEDIUM] AP-10: Code Duplication & Dead Code
- **File:** `controllers.py:28-55`, `controllers.py:72-91`, `models.py:11-40`, `models.py:78-103`, `models.py:178-235`, `models.py:306-314`, `database.py:2`, `models.py:2`
- **Description:**
  - Product payload validation is duplicated between `criar_produto` (`controllers.py:28-55`) and `atualizar_produto` (`controllers.py:72-91`), with drift causing `atualizar_produto` to skip name length and category checks.
  - Order+items assembly is copy-pasted verbatim between `get_pedidos_usuario` (`models.py:178-203`) and `get_todos_pedidos` (`models.py:210-235`).
  - Product row-to-dict mapping is duplicated 3 times (`models.py:11-21`, `models.py:31-40`, `models.py:306-314`), and user mapping twice (`models.py:78-86`, `models.py:95-103`).
  - Dead/unused imports: `import os` in `database.py:2` and `import sqlite3` in `models.py:2`.
- **Impact:** Validation inconsistencies (divergent rules between POST and PUT), higher maintenance effort, and unnecessary code noise.
- **Recommendation:** Extract shared product/user/order validators into a reusable `validators/` module, unify order querying with an optional `usuario_id` filter in `PedidoModel`, centralize row serialization per Model, and remove all unused imports.

### [MEDIUM] AP-11: Missing Input Validation, Raw Console Logging & Inconsistent Responses
- **File:** `app.py:56`, `app.py:61`, `app.py:82-85`, `controllers.py:8-11`, `controllers.py:25-91`, `controllers.py:118-121`, `controllers.py:148-252`, `controllers.py:292`
- **Description:**
  - **Missing validation:** `request.get_json()` is called without `silent=True` across all POST/PUT endpoints, and `login` (`controllers.py:167-169`), `atualizar_status_pedido` (`controllers.py:236-237`), and `executar_query` (`app.py:61`) crash with `500 AttributeError` on missing JSON bodies. No type validation exists for `preco`/`estoque`/`nome`, invalid `preco_min`/`preco_max` query params raise unhandled `ValueError` (`500`), `preco_min=0` is ignored due to truthiness check (`controllers.py:118`), `criar_usuario` lacks email/password validation, `criar_pedido` allows negative/zero `quantidade` (which increases stock!) and nonexistent `usuario_id`, and `atualizar_status_pedido` returns `200` even for nonexistent `pedido_id`.
  - **Raw `print()` logging:** 17 `print(...)` calls across `app.py` (`app.py:56, 82-85`) and `controllers.py` (`controllers.py:8, 11, 57, 61, 106, 160, 176, 179, 206-208, 217, 248, 250`) instead of Python's `logging` module.
  - **Inconsistent responses:** Some error responses include `"sucesso": False` (`controllers.py:19, 180, 204`) while most omit it; `health_check` error uses `{"status": "erro", "detalhes": ...}` (`controllers.py:292`) instead of `"erro"`.
- **Impact:** Malformed inputs trigger `500` errors or corrupt inventory (negative quantities), logs lack timestamps/levels, and API clients must handle inconsistent error schemas.
- **Recommendation:** Use `request.get_json(silent=True)` with strict schema/type/range validators (returning `400` / `404`), replace all `print()` statements with a configured `logging.Logger`, and standardize JSON response envelopes (`{"erro": ..., "sucesso": False}` on errors; consistent `"sucesso": True` on success).

### [LOW] AP-12: Magic Numbers & Hardcoded Literals
- **File:** `models.py:260-266`, `controllers.py:41`, `controllers.py:47-52`, `controllers.py:85`, `controllers.py:239`, `app.py:36`, `app.py:82-88`, `controllers.py:285`
- **Description:**
  - Revenue discount thresholds (`10000`, `5000`, `1000`) and rates (`0.1`, `0.05`, `0.02`) are embedded directly in `relatorio_vendas()` (`models.py:260-266`).
  - Product name length bounds (`2`, `200`), valid categories (`["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]`), default category (`"geral"`), valid order statuses (`["pendente", "aprovado", "enviado", "entregue", "cancelado"]`), API version (`"1.0.0"`), and port (`5000`) are hardcoded inline across multiple functions.
- **Impact:** Obscures business policies and makes rule updates error-prone when literals are duplicated across files.
- **Recommendation:** Extract all thresholds, rates, limits, allowed enums/frozensets, and app metadata into `UPPER_SNAKE_CASE` constants in `config/constants.py` / `config/settings.py`.

### [LOW] AP-13: Poor Naming & Shadowing Built-ins
- **File:** `controllers.py:14`, `controllers.py:56`, `controllers.py:64`, `controllers.py:98`, `controllers.py:137`, `controllers.py:159`, `models.py:24`, `models.py:54`, `models.py:65`, `models.py:89`, `models.py:189-195`, `models.py:220-226`
- **Description:**
  - The Python built-in `id` is shadowed in 10 places across `controllers.py` (`buscar_produto(id)`, `atualizar_produto(id)`, `deletar_produto(id)`, `buscar_usuario(id)`, local `id = ...` at lines 56 and 159) and `models.py` (`get_produto_por_id(id)`, `atualizar_produto(id, ...)`, `deletar_produto(id)`, `get_usuario_por_id(id)`).
  - Numbered cursor variables (`cursor2`, `cursor3`) and abbreviated identifier `prod` appear in `get_pedidos_usuario` (`models.py:189-195`) and `get_todos_pedidos` (`models.py:220-226`).
- **Impact:** Reduces code clarity, causes static-analysis warnings, and risks subtle bugs when referencing built-ins.
- **Recommendation:** Rename parameters and variables to descriptive domain names (`produto_id`, `usuario_id`, `pedido_id`, `produto`) and eliminate numbered cursors via single `JOIN` queries.

### [LOW] AP-14: Non-Idiomatic Code Patterns
- **File:** `controllers.py:8-11`, `controllers.py:54-61`, `controllers.py:106`, `controllers.py:160`, `controllers.py:176-179`, `controllers.py:198`, `controllers.py:206-217`, `controllers.py:247-250`, `models.py:11-21`, `models.py:144-147`
- **Description:**
  - Extensive string concatenation with `+ str(...)` instead of f-strings or parameterized logger formatting (`controllers.py:8, 11, 54, 57, 61, 106, 160, 176, 179, 206, 217, 248, 250`; `models.py:144, 146`).
  - Redundant empty check `if not itens or len(itens) == 0:` (`controllers.py:198`), mutually exclusive `if` instead of `elif` (`controllers.py:247-250`), `total = total + (...)` instead of `+=` (`models.py:147`), and manual column-by-column dict construction on `sqlite3.Row` objects instead of `dict(row)` / helper serializers.
- **Impact:** Increases boilerplate and reduces readability compared to idiomatic Python 3.
- **Recommendation:** Adopt f-strings / `%s` logger formatting, `elif` chains, augmented assignments, `dict(row)` with explicit SQL column lists, and Flask app-context lifecycle hooks.

```text
================================
Total: 14 findings
================================
```
