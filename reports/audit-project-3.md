```text
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python 3.9.6
Framework:     Flask 3.0.0
Dependencies:  Flask-SQLAlchemy 3.1.1, Flask-CORS 4.0.0, Marshmallow 3.20.1, Requests 2.31.0, python-dotenv 1.0.0
Domain:        Task Manager API (users, tasks, categories, productivity reports, and notifications)
Architecture:  Partially Layered — has models/, routes/, services/, and utils/ directories, but lacks controllers/, config/, and middlewares/; routes execute direct ORM queries and business logic, category CRUD is mixed into report_routes.py, and services/ and utils/ are largely dead code.
Source files:  15 files analyzed (~1,158 lines of code)
DB tables:     users, tasks, categories (SQLite via Flask-SQLAlchemy: sqlite:///tasks.db)
Endpoints:     22 HTTP endpoints mapped
================================
```

```text
================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python 3.9 + Flask 3.0.0 (Flask-SQLAlchemy 3.1.1)
Files:   15 analyzed | ~1,158 lines of code
```

## Summary
CRITICAL: 2 | HIGH: 4 | MEDIUM: 3 | LOW: 3

## Findings

### [CRITICAL] AP-02: Hardcoded Credentials & Sensitive Data Exposure
- **File:** `app.py:11-13`, `services/notification_service.py:7-10`, `models/user.py:16-25`, `routes/user_routes.py:33, 85, 129, 209`
- **Description:**
  - `app.py:13` hardcodes `app.config['SECRET_KEY'] = 'super-secret-key-123'` and `app.py:11` hardcodes `SQLALCHEMY_DATABASE_URI = 'sqlite:///tasks.db'` instead of loading from environment variables (`python-dotenv` is installed but unused).
  - `services/notification_service.py:7-10` hardcodes SMTP credentials (`email_user = 'taskmanager@gmail.com'`, `email_password = 'senha123'`, `email_host = 'smtp.gmail.com'`).
  - `models/user.py:21` exposes `'password': self.password` inside `User.to_dict()`, leaking password hashes in HTTP JSON responses on `GET /users/<id>` (`routes/user_routes.py:33`), `POST /users` (`routes/user_routes.py:85`), `PUT /users/<id>` (`routes/user_routes.py:129`), and `POST /login` (`routes/user_routes.py:209`).
- **Impact:** Immediate secret and credential compromise, unauthorized token forging if `SECRET_KEY` is leaked in version control, and exposure of stored password hashes to every API caller.
- **Recommendation:** Centralize all configuration and secrets in `config/settings.py` loaded from environment variables (with safe development defaults and `.env.example`), remove hardcoded SMTP credentials, and omit `password` from `User.to_dict()`.

### [CRITICAL] AP-04: Insecure Cryptography & Broken Authentication
- **File:** `models/user.py:27-32`, `routes/user_routes.py:206-211`
- **Description:**
  - `User.set_password()` (`models/user.py:29`) hashes passwords using unsalted, cryptographically broken `hashlib.md5(pwd.encode()).hexdigest()`, and `User.check_password()` (`models/user.py:32`) compares digests with `==` instead of a constant-time comparison.
  - `POST /login` (`routes/user_routes.py:210`) returns a trivially forgeable fake token: `'fake-jwt-token-' + str(user.id)`.
- **Impact:** Leaked MD5 hashes can be cracked instantaneously via rainbow tables/GPU brute force, and any attacker can impersonate any user (including admins) by guessing sequential user IDs.
- **Recommendation:** Replace MD5 hashing with `werkzeug.security.generate_password_hash` (PBKDF2/scrypt salted key stretching, already bundled with Flask) and `check_password_hash`. Replace the fake token with a cryptographically signed token (e.g., `itsdangerous.URLSafeTimedSerializer` or HMAC-SHA256 signed payload using `SECRET_KEY`) and re-hash seed users cleanly.

### [HIGH] AP-05: Fat Routes / Fat Controllers & Layer Violation
- **File:** `routes/task_routes.py:11-299`, `routes/user_routes.py:10-211`, `routes/report_routes.py:12-223`, `app.py:22-28`
- **Description:**
  - Every Blueprint handler directly performs SQLAlchemy queries (`Task.query`, `User.query`, `Category.query`, `db.session.add/commit/delete`), input validation, business rules (overdue detection, productivity metrics, authentication), and response serialization without a Controller layer.
  - `routes/report_routes.py:159-223` bundles unrelated Category CRUD endpoints (`GET/POST /categories`, `PUT/DELETE /categories/<cat_id>`) inside the reporting route module.
  - `app.py:22-28` defines `/health` and `/` endpoints directly inside the application entry point.
- **Impact:** Violates MVC and Single Responsibility Principle; business logic is tightly coupled to Flask HTTP request/response lifecycles, preventing isolated unit testing and causing heavy code duplication.
- **Recommendation:** Introduce a dedicated `controllers/` layer (`task_controller.py`, `user_controller.py`, `category_controller.py`, `report_controller.py`, `health_controller.py`), split category endpoints into `routes/category_routes.py`, keep route files thin (HTTP parsing → Controller call → response), and keep ORM queries inside Model/Repository methods.

### [HIGH] AP-06: Mutable Global State & Tight Coupling
- **File:** `app.py:9-16, 30-31`, `services/notification_service.py:5-10`, `seed.py:2`
- **Description:**
  - `app.py:9-16` instantiates a module-level global `app = Flask(__name__)` with hardcoded settings and executes `db.create_all()` at import time (`app.py:30-31`). `seed.py:2` tightly couples directly to this global `app` instance.
  - `services/notification_service.py:6-10` maintains unbounded in-memory mutable state (`self.notifications = []`) and hardcodes concrete SMTP settings inside `__init__` instead of accepting injected configuration.
- **Impact:** Import-time database side effects break test isolation and prevent creating differently configured app instances (e.g., testing vs. production); in-memory state leaks memory and does not persist across workers/restarts.
- **Recommendation:** Refactor `app.py` to use the Flask Application Factory pattern (`create_app(config_class=...)`) backed by `config/settings.py`, and inject configuration dependencies rather than hardcoding them in constructors.

### [HIGH] AP-07: Callback Hell, Swallowed Exceptions & Missing Error Middleware
- **File:** `routes/user_routes.py:86-89, 130-132, 149-151`, `routes/task_routes.py:61-62, 136, 149-152, 203, 217-219, 232-234`, `routes/report_routes.py:185-187, 206-208, 221-223`, `utils/helpers.py:45, 49, 86`
- **Description:**
  - 12 bare `except:` blocks (`routes/user_routes.py:130, 149`; `routes/task_routes.py:61, 136, 203, 232`; `routes/report_routes.py:185, 206, 221`; `utils/helpers.py:45, 49, 86`) silently swallow all exceptions (including `KeyboardInterrupt`, `SystemExit`, and unexpected bugs) with no logging.
  - `routes/task_routes.py:217-219` catches `Exception as e` and discards `e` silently.
  - Nearly every endpoint duplicates inline `try/except ... db.session.rollback(); return jsonify(...), 500` blocks because no centralized error-handling middleware exists.
- **Impact:** Silent production failures, impossible root-cause debugging, and inconsistent error payloads (especially for unhandled 404/405/415/500 errors).
- **Recommendation:** Create `middlewares/error_handler.py` with custom domain exceptions (`ValidationError`, `NotFoundError`, `ConflictError`, `AuthenticationError`, `ForbiddenError`) and centralized `@app.errorhandler(...)` hooks (explicitly preserving Werkzeug `HTTPException` status codes, logging unexpected errors with stack traces, rolling back failed DB sessions, and returning clean JSON without leaking internal stack traces). Remove all bare `except:` and inline 500 handlers from routes.

### [HIGH] AP-08: Deprecated APIs & Unsafe Runtime Configuration
- **File:** `app.py:34`, `models/user.py:14`, `models/task.py:14-15, 53`, `models/category.py:11`, `routes/user_routes.py:29, 93, 136, 155, 173`, `routes/task_routes.py:31, 41, 50, 66, 71, 114, 119, 156, 186, 193, 211, 223, 282`, `routes/report_routes.py:35, 42, 45, 71, 108, 134, 191, 212`, `services/notification_service.py:35`, `utils/helpers.py:37`, `seed.py:66-74`
- **Description:**
  - **Deprecated Python API (`datetime.utcnow()`):** Used 21 times across models, routes, services, helpers, and seed (`datetime.utcnow()` is deprecated in Python 3.12+ in favor of timezone-aware `datetime.now(timezone.utc)`).
  - **Deprecated SQLAlchemy 2.0 API (`Model.query.get(id)`):** Used 16 times (`User.query.get`, `Task.query.get`, `Category.query.get`) across `routes/user_routes.py:29, 93, 136, 155`, `routes/task_routes.py:41, 50, 66, 114, 119, 156, 186, 193, 223`, and `routes/report_routes.py:108, 191, 212`. `Query.get()` emits `LegacyAPIWarning` in SQLAlchemy 2.0+ (installed with `flask-sqlalchemy==3.1.1`).
  - **Unsafe Runtime Configuration:** `app.py:34` hardcodes `app.run(debug=True, host='0.0.0.0', port=5000)`.
- **Impact:** Deprecated APIs emit warnings and will break on Python/SQLAlchemy upgrades; `debug=True` hardcoded in startup exposes Werkzeug's interactive debugger (Remote Code Execution risk) if deployed.
- **Recommendation:** Replace all `datetime.utcnow()` calls with a shared UTC helper using `datetime.now(timezone.utc)`. Replace all `Model.query.get(id)` calls with `db.session.get(Model, id)` (and migrate legacy queries to SQLAlchemy 2.0 `db.select(...)` statements inside Models). Control `debug`, `host`, and `port` via environment variables in `config/settings.py` (defaulting `DEBUG` to `False`).

### [MEDIUM] AP-09: N+1 Queries & Missing Referential Integrity
- **File:** `routes/task_routes.py:16-58, 272-284`, `routes/user_routes.py:14-24, 140-142`, `routes/report_routes.py:15-68, 162-165, 210-223`, `database.py:1-3`, `models/task.py:12-20`
- **Description:**
  - **N+1 Queries in loops:**
    - `routes/task_routes.py:16-58` (`get_tasks`) executes `User.query.get(t.user_id)` (line 41) and `Category.query.get(t.category_id)` (line 50) inside `for t in tasks:` — **2N + 1 queries**.
    - `routes/user_routes.py:14-24` (`get_users`) evaluates `len(u.tasks)` (line 22) inside `for u in users:`, triggering one lazy-load `SELECT` per user — **N + 1 queries**.
    - `routes/report_routes.py:55-68` (`summary_report`) runs `Task.query.filter_by(user_id=u.id).all()` (line 56) inside `for u in users:` — **N + 1 queries**.
    - `routes/report_routes.py:162-165` (`get_categories`) runs `Task.query.filter_by(category_id=c.id).count()` (line 164) inside `for c in categories:` — **N + 1 queries**.
  - **Full-table scans & redundant count queries:** `routes/task_routes.py:272-284` executes 5 separate `COUNT` queries plus `Task.query.all()` to count overdue tasks in Python; `routes/report_routes.py:15-51` executes 14 separate `COUNT` queries plus `Task.query.all()`.
  - **Missing Referential Integrity:** SQLite does not enable `PRAGMA foreign_keys = ON` in `database.py`; `models/task.py:12-13` omits `ondelete` rules (`CASCADE` / `SET NULL`); `routes/report_routes.py:210-223` (`delete_category`) deletes a category without nullifying `Task.category_id`, leaving orphan foreign keys; `routes/user_routes.py:140-142` deletes user tasks one by one in a Python loop instead of cascade/bulk deletion.
- **Impact:** Latency scales linearly with row count (N+1 round-trips and full-table memory loads); deleting categories leaves corrupted dangling foreign keys in SQLite.
- **Recommendation:** Enable `PRAGMA foreign_keys = ON` via a SQLAlchemy `connect` event listener for SQLite; configure `ondelete='CASCADE'` on `tasks.user_id` (with `cascade='all, delete-orphan'`) and `ondelete='SET NULL'` on `tasks.category_id`; use `joinedload(Task.user, Task.category)` in `get_tasks`, and replace all loop counts/aggregations with single SQL `LEFT OUTER JOIN` / `GROUP BY` / `CASE` queries.

### [MEDIUM] AP-10: Code Duplication & Dead Code
- **File:** `models/task.py:3, 39-60`, `models/user.py:34-38`, `routes/task_routes.py:7, 17-38, 70-78, 92-143, 163-209, 281-293`, `routes/user_routes.py:6, 60-71, 103-121, 163-181`, `routes/report_routes.py:7-8, 34-43, 67, 133-136, 153`, `services/notification_service.py:1-48`, `utils/helpers.py:1-116`, `app.py:7`
- **Description:**
  - **Duplicated business logic:** `Task.is_overdue()` (`models/task.py:51-60`) is defined but never called; its exact nested `if` check is copy-pasted 6 times (`routes/task_routes.py:30-38, 70-78, 281-284`; `routes/user_routes.py:172-181`; `routes/report_routes.py:34-43, 133-136`).
  - **Duplicated validation & serialization:** Task validation is duplicated across `create_task`, `update_task`, `Task.validate_status/priority` (unused), and `utils/helpers.py:56-107` (unused). User validation is duplicated across `create_user`, `update_user`, and `utils/helpers.py:19-23` (unused). Completion-rate math is duplicated 3 times despite `calculate_percentage` being imported in `routes/report_routes.py:7` and unused. Task serialization is manually re-implemented in `routes/task_routes.py:17-28` and `routes/user_routes.py:163-170` instead of reusing `Task.to_dict()`.
  - **Dead code & unused imports:** `services/notification_service.py` is never imported anywhere; `utils/helpers.py` functions and constants (lines 109-116) are never invoked; `User.is_admin()` (`models/user.py:34-38`) is unused; unused imports exist in `app.py:7` (`os, sys, json`), `models/task.py:3` (`json`), `routes/user_routes.py:6` (`hashlib, json`), `routes/task_routes.py:7` (`json, os, sys, time`), `routes/report_routes.py:7-8` (`format_date, calculate_percentage, json`), and `utils/helpers.py:3-7` (`os, json, sys, math, hashlib`).
- **Impact:** Bug fixes require editing multiple copy-pasted locations; unintegrated dead modules mislead developers and bloat maintenance surface.
- **Recommendation:** Consolidate reusable validation/calculation helpers in `utils/validators.py` (or clean `utils/helpers.py`), reuse `Task.to_dict()` and `Task.is_overdue()` everywhere, remove unused imports and dead modules (`services/notification_service.py`), and keep only actively used utilities.

### [MEDIUM] AP-11: Missing Input Validation, Raw Console Logging & Inconsistent Responses
- **File:** `routes/task_routes.py:86, 92-111, 147, 151, 160-180, 215, 230, 258-262`, `routes/user_routes.py:45, 61, 83, 88, 97, 104, 113, 147, 188`, `routes/report_routes.py:170-202`, `services/notification_service.py:21, 24`, `utils/helpers.py:38-40`, `app.py:24`
- **Description:**
  - **Missing/unsafe validation:** `routes/task_routes.py:258, 261` cast `int(priority)` and `int(user_id)` without validation (non-numeric query params raise unhandled `ValueError` → 500). `routes/report_routes.py:195` (`update_category`) does not check if `request.get_json()` returned `None` before checking `'name' in data` (`TypeError` → 500) and never validates `color` format (`#RRGGBB`) or `name` type. Type checks are missing for `title`, `priority` (booleans/strings cause crashes or slip through), `email`, and `password`. Calling `request.get_json()` without `silent=True` causes Flask to return HTML 415/400 pages instead of JSON on malformed/missing `Content-Type`. The email regex (`routes/user_routes.py:61, 104`) accepts domain strings without a dot (e.g., `user@localhost`).
  - **Raw `print()` logging:** Operational logs use raw `print()` (`routes/user_routes.py:83, 88, 147`; `routes/task_routes.py:147, 151, 215, 230`; `services/notification_service.py:21, 24`; `utils/helpers.py:38, 40`) instead of Python's `logging` module.
  - **Inconsistent responses/timestamps:** `app.py:24` uses local `datetime.datetime.now()` while all other endpoints use UTC, and timestamps use `str(dt)` instead of ISO-8601 `.isoformat()`.
- **Impact:** Malformed inputs trigger unhandled 500s or HTML error responses in a JSON API; raw `print()` lacks log levels, structured metadata, and proper stream handling in production.
- **Recommendation:** Validate all JSON bodies (`request.get_json(silent=True)`), field types/ranges, hex color codes, email format, and integer query parameters via centralized validators raising `ValidationError` (400). Replace all `print()` statements in application code with Python's `logging` module and standardize UTC ISO-8601 timestamps.

### [LOW] AP-12: Magic Numbers & Hardcoded Literals
- **File:** `routes/task_routes.py:95, 98, 103, 109, 111, 135, 164, 166, 174, 179, 202, 293`, `routes/user_routes.py:64, 70, 113, 118`, `routes/report_routes.py:24-28, 45, 67, 130, 153, 180`, `models/category.py:10`, `models/task.py:10-11, 40, 47`, `utils/helpers.py:52, 62, 74, 82, 109-116`, `app.py:34`
- **Description:** Unnamed literals are scattered across business rules and validations: title bounds (`3`, `200`), priority bounds (`1`, `5`, default `3`, high-priority threshold `2`), password minimum length (`4`), recent-activity window (`7` days), valid statuses (`['pending', 'in_progress', 'done', 'cancelled']`), valid roles (`['user', 'admin', 'manager']`), date format (`'%Y-%m-%d'`), hex color length (`7`) and default (`'#000000'`), and default server port (`5000`). Even `utils/helpers.py:109-116` defines several constants that are never referenced inside the same file.
- **Impact:** Obscures business rules and increases risk of drift when limits or enums change.
- **Recommendation:** Centralize domain constants in `config/constants.py` using `UPPER_SNAKE_CASE` (e.g., `VALID_TASK_STATUSES`, `MIN_PRIORITY`, `MAX_PRIORITY`, `HIGH_PRIORITY_THRESHOLD`, `MIN_TITLE_LENGTH`, `MAX_TITLE_LENGTH`, `MIN_PASSWORD_LENGTH`, `VALID_USER_ROLES`, `RECENT_ACTIVITY_DAYS`, `DEFAULT_CATEGORY_COLOR`, `DATE_FORMAT`) and import them across models, validators, and controllers.

### [LOW] AP-13: Poor Naming & Shadowing Built-ins
- **File:** `routes/user_routes.py:14, 37, 141, 161`, `routes/task_routes.py:16, 50, 119, 193, 266, 280`, `routes/report_routes.py:24-28, 33, 55, 59, 120, 162, 189-212`, `models/category.py:14`, `models/task.py:46`, `models/user.py:27, 31`, `services/notification_service.py:44`, `utils/helpers.py:25, 81`, `seed.py:16-57, 78-79`
- **Description:** Cryptic single-letter and numbered/abbreviated variable names are pervasive: `u`, `t`, `c`, `d`, `p`, `s`, `n`, `cat`, `cat_id`, `pwd`, `p1`–`p5`, `u1`–`u3`, `c1`–`c4`, `td`.
- **Impact:** Degrades readability and slows down code review and maintenance.
- **Recommendation:** Rename variables and parameters to descriptive domain identifiers (`user`, `task`, `category`, `category_id`, `password`, `priority_counts`, `seed_users`, `seed_categories`, `task_payload`).

### [LOW] AP-14: Non-Idiomatic Code Patterns
- **File:** `app.py:7`, `models/user.py:35-38`, `models/task.py:23-35, 41-60`, `routes/user_routes.py:6, 162-181, 210`, `routes/task_routes.py:7, 17-38, 70-78, 140, 207, 284`, `routes/report_routes.py:37, 61, 122-136`, `utils/helpers.py:21-23, 52-54, 62, 82, 102`
- **Description:**
  - `type(tags) == list` (`routes/task_routes.py:140, 207`; `utils/helpers.py:102`) instead of `isinstance(tags, list)`.
  - Verbose `if cond: return True else: return False` and deeply nested boolean assignments (`models/user.py:35-38`, `models/task.py:41-60`, `routes/task_routes.py:30-38, 70-78`, `routes/user_routes.py:172-181`, `utils/helpers.py:21-23, 52-54`).
  - String concatenation `'fake-jwt-token-' + str(user.id)` (`routes/user_routes.py:210`) instead of f-strings.
  - Manual increments `x = x + 1` (`routes/task_routes.py:284`; `routes/report_routes.py:37, 61, 122, 124, 126, 128, 131, 136`) instead of `+= 1` or SQL/generator aggregation.
  - Multiple imports on one line (`app.py:7`, `routes/user_routes.py:6`, `routes/task_routes.py:7`), non-chained range checks (`p >= 1 and p <= 5`), repeated `!=` checks instead of `not in`, and key-by-key dict construction (`models/task.py:23-35`).
- **Impact:** Increases visual clutter and violates PEP 8 / Pythonic best practices.
- **Recommendation:** Use `isinstance()`, direct boolean expressions, chained comparisons (`1 <= priority <= 5`), `not in` membership checks, dict literals, list comprehensions, f-strings, and one import per line.

```text
================================
Total: 12 findings
================================
```
