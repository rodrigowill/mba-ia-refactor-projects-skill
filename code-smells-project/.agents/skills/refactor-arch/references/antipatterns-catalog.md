# Anti-Patterns & Code Smells Catalog (Phase 2)

Use this catalog to audit **every source file** in the project. Every finding MUST include the **exact file path and line number(s)** verified directly from the source code.

## Severity Scale

- **CRITICAL:** Severe architectural or security flaws that expose sensitive data, allow exploitation (SQL Injection, arbitrary execution, hardcoded credentials, broken crypto/auth), or completely collapse separation of concerns (God Class/Module).
- **HIGH:** Strong violations of MVC or SOLID principles that severely impair maintainability, testability, or reliability (Fat Routes/Controllers, mutable global state, tight coupling, callback hell, swallowed exceptions, deprecated APIs, unsafe runtime config).
- **MEDIUM:** Performance bottlenecks, standardization gaps, code duplication, dead code, missing input validation, or poor observability.
- **LOW:** Readability improvements, magic numbers, poor naming, or non-idiomatic constructs.

---

## CRITICAL Anti-Patterns

### AP-01: SQL Injection & Arbitrary Query Execution
- **Severity:** `CRITICAL`
- **Detection Signals:**
  - SQL strings built with string concatenation (`+`), template literals (`` `SELECT ... ${var}` ``), f-strings (`f"SELECT ... {var}"`), or `.format()` / `%` formatting using user input.
  - Endpoints that accept raw SQL from HTTP requests and execute it directly against the database (e.g., arbitrary query execution endpoints).
  - Unauthenticated destructive administrative endpoints (e.g., endpoints that truncate or reset database tables without authorization).
- **Impact:** Attackers can read, modify, or destroy the entire database or bypass authentication.

### AP-02: Hardcoded Credentials & Sensitive Data Exposure
- **Severity:** `CRITICAL`
- **Detection Signals:**
  - Hardcoded secrets, API keys, JWT secrets, SMTP passwords, or DB passwords in source code (e.g., `SECRET_KEY = 'hardcoded-secret'`, `dbPassword: '...'`, `apiKey: 'sk_live_...'`, `smtp_password = '...'`).
  - Passwords stored in plaintext in the database or returned in API JSON responses (`to_dict()` or query projections including `password` / `senha`).
  - Sensitive data (credit card numbers, passwords, secret keys, API tokens, internal DB paths) exposed in `console.log`/`print` statements or in `/health` endpoints.
- **Impact:** Immediate credential compromise, compliance violations (PCI-DSS/LGPD), and unauthorized system access.

### AP-03: God Class / God Module
- **Severity:** `CRITICAL`
- **Detection Signals:**
  - A single class or file (often > 120–150 lines) handling multiple unrelated domains (e.g., users, products, orders, reports) or combining DB initialization, HTTP routing, business rules, payment processing, and logging in one unit.
  - High fan-out and multiple reasons to change (severe Single Responsibility Principle violation).
- **Impact:** Impossible to test in isolation; high regression risk on every edit; severe merge conflicts and cognitive load.

### AP-04: Insecure Cryptography & Broken Authentication
- **Severity:** `CRITICAL`
- **Detection Signals:**
  - Weak/broken hash algorithms for passwords (`MD5`, `SHA1`) without salt or key stretching.
  - Custom/homegrown "encryption" or obfuscation loops (e.g., repeated Base64 encoding instead of a real password hash).
  - Predictable or fake authentication tokens (e.g., `'token-' + user.id`) or plaintext password comparison.
- **Impact:** Stored credentials can be cracked trivially; authentication tokens can be forged for any user.

---

## HIGH Anti-Patterns

### AP-05: Fat Routes / Fat Controllers & Layer Violation
- **Severity:** `HIGH`
- **Detection Signals:**
  - Route/Blueprint handlers (`@app.route`, `@bp.route`, `app.get/post`) containing direct database queries, complex business calculations, multi-step transactions, and input validation without delegating to Controllers/Models.
  - Controllers executing raw SQL directly (bypassing the Model layer).
  - Unrelated domain endpoints bundled into the wrong route file (e.g., CRUD endpoints for one resource placed inside an unrelated reporting or utility route file).
- **Impact:** Breaks MVC separation, causes massive duplication, and prevents unit testing business logic independently of HTTP.

### AP-06: Mutable Global State & Tight Coupling
- **Severity:** `HIGH`
- **Detection Signals:**
  - Module-level mutable variables shared across requests (e.g., in-memory cache dictionaries/objects, mutable global counters, or global singleton DB connections with `check_same_thread=False`).
  - Hardcoded instantiation of concrete dependencies inside business classes instead of injecting configuration or repositories.
- **Impact:** Race conditions under concurrency, memory leaks, unpredictable test state, and inability to swap implementations.

### AP-07: Callback Hell, Swallowed Exceptions & Missing Error Middleware
- **Severity:** `HIGH`
- **Detection Signals:**
  - Deeply nested asynchronous callbacks (3+ levels — "Pyramid of Doom") with manual counter tracking (`pending--`).
  - Bare `except:` clauses in Python or ignored `err` parameters in Node.js callbacks that hide failures or return generic errors without logging.
  - Repetitive `try/except` or `if (err) return res.status(500)...` blocks in every single handler instead of centralized error handling middleware.
- **Impact:** Silent failures, partial/corrupted state on mid-flow errors, difficult debugging, and unreadable control flow.

### AP-08: Deprecated APIs & Unsafe Runtime Configuration
- **Severity:** `HIGH`
- **Detection Signals (Deprecated APIs — ALWAYS check for these):**
  - **Python / Standard Library:** `datetime.utcnow()` or `datetime.utcfromtimestamp()` (deprecated in Python 3.12+; replace with `datetime.now(timezone.utc)`), `distutils`, `imp`, `cgi`, `pkg_resources`.
  - **Python / SQLAlchemy & Flask:** `Model.query.get(id)` or `Session.query(Model).get(id)` (deprecated in SQLAlchemy 2.0+; replace with `db.session.get(Model, id)`), `@app.before_first_request` (removed in Flask 2.3+), `flask.Markup` / `flask.escape` (moved to `markupsafe`).
  - **Node.js / Express:** `new Buffer(...)` (deprecated/unsafe — note that `Buffer.from()` / `Buffer.alloc()` are the **modern** replacements, do NOT flag `Buffer.from()` as deprecated), `url.parse()` (deprecated; use `new URL()`), `crypto.createCipher()` / `createDecipher()` (removed/deprecated; use `createCipheriv`), `res.send(status, body)` or `res.json(status, body)` (deprecated in Express 4+; use `res.status(status).json(body)`), `req.param()` (deprecated), `bodyParser()` without explicit parsers.
  - **General:** Any library method marked deprecated in the detected framework/runtime version.
- **Detection Signals (Unsafe Runtime Config):**
  - `debug=True` / `DEBUG = True` hardcoded in application startup or config instead of controlled by environment variables.
- **Impact:** Future runtime/library upgrades break the application; `debug=True` in production exposes interactive debuggers and stack traces (RCE risk).

---

## MEDIUM Anti-Patterns

### AP-09: N+1 Queries & Missing Referential Integrity
- **Severity:** `MEDIUM`
- **Detection Signals:**
  - Executing database queries (`cursor.execute`, `db.get`, `db.all`, `Model.query.get`, `Model.query.filter_by`) inside `for` / `.forEach()` loops — especially nested loops querying child records and related entities one by one.
  - Fetching all rows into memory (`Model.query.all()`) just to count or filter in application code instead of aggregating in SQL.
  - Deleting parent records (e.g., `DELETE FROM users WHERE id = ?`) without cascading or cleaning up dependent records (`enrollments`, `payments`, `tasks`), leaving orphan rows.
- **Impact:** Severe latency and I/O degradation as data grows; inconsistent/corrupted relational data.

### AP-10: Code Duplication & Dead Code
- **Severity:** `MEDIUM`
- **Detection Signals:**
  - Identical or near-identical validation rules, domain checks (e.g., overdue calculation repeated across routes even when a model method already exists), or serialization blocks duplicated across multiple functions/files.
  - Unused imports, unused exported/module-level variables, or entire unused helper/service modules left unintegrated in the codebase.
- **Impact:** Bug fixes must be applied in multiple places; dead code increases maintenance noise and confusion.

### AP-11: Missing Input Validation, Raw Console Logging & Inconsistent Responses
- **Severity:** `MEDIUM`
- **Detection Signals:**
  - Missing validation on route parameters (`:id` not checked as positive integer), missing JSON body null-checks, or missing type/range checks on payload fields.
  - Using `print(...)` or `console.log(...)` for operational logging instead of a proper logger (`logging` module in Python or structured logger helper in Node.js).
  - Mixing plain-text responses (`res.send("...")`) and JSON responses (`res.json({...})`) inconsistently across endpoints in a REST API.
- **Impact:** Unhandled 500 errors on malformed inputs, poor observability in production, and fragile API consumers.

---

## LOW Anti-Patterns

### AP-12: Magic Numbers & Hardcoded Literals
- **Severity:** `LOW`
- **Detection Signals:**
  - Unexplained numeric or string literals embedded in business logic or validations (e.g., pricing/discount thresholds, percentage rates, min/max string lengths, arbitrary loop iteration counts, magic prefixes, or day offsets) without named constants.
- **Impact:** Obscures business intent and makes policy changes error-prone.

### AP-13: Poor Naming & Shadowing Built-ins
- **Severity:** `LOW`
- **Detection Signals:**
  - Cryptic single-letter or abbreviated variable names (`u`, `e`, `p`, `d`, `t`, `c`, `cid`, `cc`) or numbered temporary/cursor variables (`cur2`, `res2`, `tmp3`).
  - Shadowing language built-ins (e.g., `id`, `type`, `list` as parameter/variable names in Python).
- **Impact:** Reduces readability and slows down onboarding and code review.

### AP-14: Non-Idiomatic Code Patterns
- **Severity:** `LOW`
- **Detection Signals:**
  - Python: `type(x) == list` instead of `isinstance(x, list)`; verbose `if cond: return True else: return False` instead of `return bool(cond)`; `+ str(x)` concatenation instead of f-strings.
  - JavaScript: `let` used for variables that are never reassigned (should be `const`); `var` declarations; `const self = this` workarounds instead of arrow functions / `async-await`.
- **Impact:** Makes the codebase noisy and harder to maintain cleanly.
