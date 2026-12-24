# Target MVC Architecture Guidelines (Phase 3)

Use these guidelines to design and execute the **Phase 3** refactoring toward a clean, idiomatic **Model-View-Controller (MVC)** architecture in any backend stack.

## 1. Layer Responsibilities (Technology-Agnostic)

| Layer | Responsibility | Must NOT Do |
|---|---|---|
| **Config (`config/`)** | Centralize all environment-driven settings (`PORT`, `DEBUG`, `SECRET_KEY`, `DATABASE_URL`/path, SMTP/gateway keys) with safe dev defaults and zero hardcoded production secrets. | Contain business logic or database queries. |
| **Database (`database` / `config/database`)** | Manage DB engine/connection lifecycle, schema initialization, seed logic (separated cleanly), and safe session/connection scoping. | Contain HTTP routing or domain validation. |
| **Models (`models/`)** | Represent domain entities and encapsulate all data access (parameterized SQL queries or ORM operations), safe serialization (`to_dict` without secrets), and entity-level domain helpers. Separated by domain. | Read HTTP `request`/`req` objects or return HTTP status codes. |
| **Controllers (`controllers/`)** | Orchestrate application flow per domain: validate inputs (using reusable validators), coordinate model/service calls, apply business rules, and prepare structured responses or raise typed `AppError` exceptions. | Execute raw SQL directly, register raw framework routes inline, or swallow unexpected exceptions with `except Exception as e: return jsonify({"error": str(e)}), 500` (let centralized error middleware handle 500s). |
| **Views / Routes (`views/` or `routes/`)** | Define HTTP endpoints (Flask Blueprints, Express Routers, etc.), map URL paths and HTTP methods to Controller handlers, and format HTTP responses. One file per domain (never mix unrelated domains). | Contain SQL queries, DB connections (`get_db()`), complex loops, or business logic — **this includes `/health` and `/admin/*` endpoints**, which must also delegate to Controllers/Models. |
| **Middlewares (`middlewares/`)** | Provide cross-cutting concerns: centralized error handling (mapping typed `AppError`/validation/404/500 errors to clean JSON without leaking raw stack traces or `str(e)`), request logging, and security headers/CORS. | Contain domain-specific business rules. |
| **Entry Point (`app.py` / `src/app.js`)** | Thin composition root: load config, initialize DB, register routes/blueprints, attach error-handling middleware, and expose the `app` instance (plus `if __name__ == '__main__'` / server boot). | Define inline business/DB endpoints (even `/health` should delegate to a controller/model) or God Classes. |

> Optional supporting modules (`utils/` or `services/`) are allowed when genuinely used (e.g., password hashing, date parsing, notifications), but remove dead/unused code rather than leaving orphan modules.

---

## 2. Reference Directory Layouts

### Python / Flask (Monolithic → MVC or Partially Layered → MVC)
```text
project-root/
├── app.py                        # Thin composition root & entry point
├── config/
│   ├── __init__.py
│   └── settings.py               # Env vars, constants, app config
├── database.py                   # DB connection/ORM setup (no global unsafe state)
├── models/
│   ├── __init__.py
│   └── <domain>_model.py         # One model module per domain
├── controllers/
│   ├── __init__.py
│   └── <domain>_controller.py    # One controller module per domain
├── views/                        # (or routes/ if already established in project)
│   ├── __init__.py
│   └── <domain>_routes.py        # Blueprints mapping routes -> controllers
├── middlewares/
│   ├── __init__.py
│   └── error_handler.py          # Centralized HTTP & exception error handlers
└── utils/                        # Optional: shared validators, crypto, constants
```

### Node.js / Express (Monolithic → MVC)
```text
project-root/
└── src/
    ├── app.js                    # Thin composition root & server bootstrap
    ├── config/
    │   ├── settings.js           # Env vars, constants (no hardcoded secrets)
    │   └── database.js           # Promisified SQLite/DB wrapper & schema init
    ├── models/
    │   └── <domain>Model.js      # Parameterized queries per domain
    ├── controllers/
    │   └── <domain>Controller.js # Async/await request orchestration per domain
    ├── views/                    # (or routes/ — express.Router per domain)
    │   └── <domain>Routes.js
    ├── middlewares/
    │   └── errorHandler.js       # Centralized Express (err, req, res, next) handler
    └── utils/
        └── crypto.js             # Secure password hashing (Node built-in crypto)
```

---

## 3. Adapting to Project Maturity

- **Monolithic / Flat Projects:**
  - Split God Classes / God Modules into domain-specific `models/`, `controllers/`, and `views/` (or `routes/`).
  - Keep the original entry point command working (e.g., `python app.py` or `npm start` / `node src/app.js`) so scripts and users run the app identically.
- **Partially Organized Projects:**
  - Respect working idioms already in place (e.g., if the project already uses Flask-SQLAlchemy and `routes/` with Blueprints, keep `routes/` as the Views/Routes layer and add `controllers/`, `config/`, and `middlewares/`).
  - Split misplaced domain endpoints into their own route + controller modules when unrelated resources are bundled into the same route file.
  - Reuse existing model helper methods instead of duplicating domain checks across routes, and remove duplicate/dead code.
  - Keep existing `seed.py` or helper scripts compatible with any updated imports.

---

## 4. Backward Compatibility & Dependency Contract

1. **Preserve API Contract:** Every original business endpoint (URL path, HTTP method, request payload fields, and expected response keys/status codes) MUST continue working after refactoring.
   - *Exception for critical security fixes:* Never return plaintext/hashed passwords or `SECRET_KEY` in API responses. If an unauthenticated backdoor or arbitrary-SQL execution endpoint exists, remove or strictly disable/protect it and note it clearly in the Phase 3 summary.
2. **Avoid Unnecessary New Dependencies:** Prefer standard library / built-in modules (`os`, `logging`, `datetime`, `hmac`, `hashlib.pbkdf2_hmac`, `werkzeug.security` already bundled with Flask; Node.js built-in `crypto` `scryptSync`/`randomBytes`) so the refactored project boots cleanly in the existing environment without requiring external package installs.
3. **Clean Up Obsolete Files:** Remove or replace legacy monolithic God Files once migrated into MVC packages so no dead code remains.
