# Phase 1 & Phase 2 — Architectural Audit Report

```text
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      JavaScript (Node.js v22.15.0, CommonJS)
Framework:     Express ^4.18.2
Dependencies:  express ^4.18.2, sqlite3 ^5.1.6
Domain:        LMS / E-commerce Course Checkout API (users, courses, enrollments, payments, audit_logs)
Architecture:  Monolithic / Flat — 3 files under src/ with a single AppManager God Class mixing DB setup, HTTP routing, business logic, and persistence
Source files:  3 files analyzed (~180 lines of code)
DB tables:     users, courses, enrollments, payments, audit_logs
Endpoints:     3 HTTP endpoints mapped (POST /api/checkout, GET /api/admin/financial-report, DELETE /api/users/:id)
================================
```

```text
================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express ^4.18.2
Files:   3 analyzed | ~180 lines of code
```

## Summary
CRITICAL: 3 | HIGH: 4 | MEDIUM: 3 | LOW: 3

## Findings

### [CRITICAL] AP-02: Hardcoded Credentials & Sensitive Data Exposure
- **File:** `src/utils.js:1-7`, `src/AppManager.js:18`, `src/AppManager.js:45`, `src/AppManager.js:68`
- **Description:**
  - `src/utils.js:1-7` hardcodes credentials and production secrets directly in source code (`dbUser: "admin_master"`, `dbPass: "senha_super_secreta_prod_123"`, `paymentGatewayKey: "pk_live_1234567890abcdef"`, `smtpUser: "no-reply@fullcycle.com.br"`).
  - `src/AppManager.js:45` logs the full raw credit card number (`cc`) and the production payment gateway secret key (`config.paymentGatewayKey`) in plaintext via ``console.log(`Processando cartão ${cc} na chave ${config.paymentGatewayKey}`)``.
  - `src/AppManager.js:18` seeds a user with a plaintext password (`'123'`), and `src/AppManager.js:68` falls back to a hardcoded weak password (`"123456"`) when `pwd` is omitted.
- **Impact:** Immediate compromise of credentials and gateway keys in version control and logs; severe PCI-DSS and LGPD compliance violation from logging full PAN (credit card) numbers.
- **Recommendation:** Move all configuration/secrets into `src/config/settings.js` backed by `process.env` (without committing real secrets), mask card numbers in logs (e.g., last 4 digits only) while never logging API keys or passwords, hash seeded passwords securely, and require explicit password validation instead of defaulting to `"123456"`.

### [CRITICAL] AP-03: God Class / God Module
- **File:** `src/AppManager.js:4-139`
- **Description:** `AppManager` (141 lines) concentrates every single concern of the entire application in one class: SQLite connection management (`constructor`, line 7), DDL schema creation and database seeding (`initDb`, lines 10–23), HTTP route registration and payload parsing (`setupRoutes`, lines 25–138), user onboarding and password hashing (lines 40, 66–72), payment processing simulation (lines 43–48), enrollment/payment/audit persistence (lines 50–61), caching (line 59), financial reporting aggregation (lines 80–129), and user deletion (lines 131–137).
- **Impact:** Complete violation of the Single Responsibility Principle and MVC separation; impossible to unit test business rules or queries in isolation, high regression risk, and severe cognitive load.
- **Recommendation:** Decompose `AppManager` into a clean MVC structure with `src/config/` (settings & database), `src/models/` (`UserModel`, `CourseModel`, `EnrollmentModel`, `PaymentModel`, `AuditLogModel`, `ReportModel`), `src/controllers/` (`CheckoutController`, `ReportController`, `UserController`), `src/routes/` (Express routers per domain), and `src/middlewares/` (centralized error handler and request validation).

### [CRITICAL] AP-04: Insecure Cryptography & Broken Authentication
- **File:** `src/utils.js:17-23`, `src/AppManager.js:18`, `src/AppManager.js:68`
- **Description:** `badCrypto(pwd)` (`src/utils.js:17-23`) implements a broken custom password "hash" by repeating `Buffer.from(pwd).toString('base64').substring(0, 2)` 10,000 times and slicing the first 10 characters (`hash.substring(0, 10)`). It uses no salt, is deterministic and trivially reversible, causes massive collisions (all passwords sharing the first ~1.5 bytes produce the exact same hash), and burns CPU needlessly. Additionally, the seeded user at `src/AppManager.js:18` stores `'123'` in plaintext.
- **Impact:** Stored user passwords can be trivially reversed or collided, leading to full account compromise.
- **Recommendation:** Replace `badCrypto` with Node.js's built-in `crypto.scrypt` / `crypto.scryptSync` (or `crypto.pbkdf2Sync`) using a cryptographically random per-user salt (`crypto.randomBytes(16)`) and timing-safe verification (`crypto.timingSafeEqual`), and hash the seed user password with the same function.

### [HIGH] AP-05: Fat Routes / Fat Controllers & Layer Violation
- **File:** `src/AppManager.js:28-78`, `src/AppManager.js:80-129`, `src/AppManager.js:131-137`
- **Description:** All three HTTP route handlers execute raw SQL directly via `this.db.get`/`this.db.all`/`this.db.run` and contain all business logic inline:
  - `POST /api/checkout` (`src/AppManager.js:28-78`) executes 6 SQL statements, runs payment authorization, hashes passwords, writes audit logs, and mutates cache inside the route callback.
  - `GET /api/admin/financial-report` (`src/AppManager.js:80-129`) runs 4 SQL queries and performs revenue summation and student DTO mapping inside the route handler.
  - `DELETE /api/users/:id` (`src/AppManager.js:131-137`) runs raw SQL deletion directly in the route and is co-located with unrelated checkout and admin report endpoints.
- **Impact:** Breaks MVC boundaries completely; prevents reuse and isolated testing of domain and persistence logic.
- **Recommendation:** Keep `src/routes/` strictly thin (routing + middleware wiring only), move HTTP orchestration to `src/controllers/`, and encapsulate all SQL queries and transactions inside `src/models/`.

### [HIGH] AP-06: Mutable Global State & Tight Coupling
- **File:** `src/utils.js:9-15`, `src/utils.js:25`, `src/AppManager.js:7`, `src/app.js:8-10`
- **Description:**
  - `src/utils.js:9-15, 25` declares module-level mutable state (`let globalCache = {}` and `let totalRevenue = 0`) mutated across requests by `logAndCache()` with no size limit or eviction policy.
  - `src/AppManager.js:7` hardcodes concrete `new sqlite3.Database(':memory:')` instantiation inside `constructor()` instead of receiving an injected database abstraction, tightly coupling the class to `sqlite3` and `utils.config`.
  - `src/app.js:8-10` instantiates `AppManager` and calls `initDb()` synchronously without awaiting database readiness before `app.listen()`.
- **Impact:** Unbounded memory leak in `globalCache`, race conditions at startup and across tests, and inability to swap or mock the database connection.
- **Recommendation:** Remove mutable global state (`globalCache`, `totalRevenue`), centralize async database initialization in `src/config/database.js`, inject database/model dependencies cleanly, and `await` DB initialization before starting the HTTP server.

### [HIGH] AP-07: Callback Hell, Swallowed Exceptions & Missing Error Middleware
- **File:** `src/AppManager.js:37-77`, `src/AppManager.js:83-128`, `src/AppManager.js:133-136`, `src/app.js:5-11`
- **Description:**
  - **Callback Hell:** `POST /api/checkout` (`src/AppManager.js:37-77`) nests callbacks 5–6 levels deep without wrapping enrollment, payment, and audit inserts in a transaction (partial failure leaves orphan enrollments). `GET /api/admin/financial-report` (`src/AppManager.js:83-128`) nests 4 callback levels synchronized via fragile manual counters (`coursesPending`, `enrPending`).
  - **Swallowed Exceptions:** `err` is completely ignored in `audit_logs` insert (`src/AppManager.js:57`), in three nested report queries (`src/AppManager.js:92, 104, 106` — where an error leaves `enrollments` undefined and crashes the process on `enrollments.length` at line 93), and in `DELETE /api/users/:id` (`src/AppManager.js:133`). Line 38 (`if (err || !course)`) also conflates database errors with HTTP 404.
  - **Missing Error Middleware:** No Express `(err, req, res, next)` error handler exists in `src/app.js`; inline `res.status(500).send(...)` blocks are repeated at lines 41, 51, 55, 70, and 84.
- **Impact:** Uncaught exceptions crash the server, failed DB operations silently report success or corrupt state, and control flow is brittle and hard to maintain.
- **Recommendation:** Wrap `sqlite3` calls in Promises (`async/await`) with transactional support (`BEGIN`/`COMMIT`/`ROLLBACK`) for checkout, forward all unexpected errors via `next(err)`, and register centralized `errorHandler` and `notFoundHandler` middlewares in `src/middlewares/errorHandler.js`.

### [HIGH] AP-08: Deprecated APIs & Unsafe Runtime Configuration
- **File:** `src/AppManager.js:1`, `src/AppManager.js:7`, `src/utils.js:6`
- **Description:** No deprecated Node.js/Express APIs (such as `new Buffer()`, `url.parse()`, or `res.send(status, body)`) were detected (`Buffer.from()` in `src/utils.js:20` is modern). However, runtime configuration is unsafe/hardcoded: `src/AppManager.js:1` unconditionally activates `sqlite3.verbose()` debugging mode (which captures long stack traces with runtime overhead in production regardless of `NODE_ENV`), `src/utils.js:6` hardcodes `port: 3000`, and `src/AppManager.js:7` hardcodes `':memory:'` without environment-variable overrides.
- **Impact:** Production performance degradation and verbose debug stack traces from unconditional `sqlite3.verbose()`, plus inability to configure runtime environments without editing source code.
- **Recommendation:** Gate `sqlite3.verbose()` strictly on a development/debug flag (`process.env.NODE_ENV === 'development'` or `DB_VERBOSE=true`) and load `PORT`, `DB_PATH`, `PAYMENT_GATEWAY_KEY`, and `NODE_ENV` from `process.env` with safe defaults in `src/config/settings.js`.

### [MEDIUM] AP-09: N+1 Queries & Missing Referential Integrity
- **File:** `src/AppManager.js:12-16`, `src/AppManager.js:83-128`, `src/AppManager.js:131-137`
- **Description:**
  - **Nested N+1 Queries (`src/AppManager.js:83-128`):** `GET /api/admin/financial-report` fetches all courses (line 83), then runs a query per course inside `courses.forEach` (lines 89–92) to fetch enrollments, and then inside `enrollments.forEach` (lines 102–106) executes 2 queries per enrollment (`users` at line 104 and `payments` at line 106) — totaling `1 + N + 2M` database round-trips.
  - **Missing Referential Integrity (`src/AppManager.js:12-16, 131-137`):** `enrollments` (line 14) and `payments` (line 15) define zero `FOREIGN KEY` constraints, `PRAGMA foreign_keys = ON` is never enabled on the SQLite connection, and `DELETE /api/users/:id` (line 133) deletes only the `users` row, leaving orphaned `enrollments` and `payments` rows behind (explicitly admitted at line 135).
- **Impact:** Severe latency explosion as courses and enrollments grow; permanent relational data corruption with orphan enrollments and payments after user deletion.
- **Recommendation:** Replace the nested loops in `/api/admin/financial-report` with a single SQL `LEFT JOIN` query across `courses`, `enrollments`, `users`, and `payments`. Enable `PRAGMA foreign_keys = ON` on connection open and define explicit `FOREIGN KEY (...) REFERENCES ... ON DELETE CASCADE` constraints on `enrollments` and `payments`.

### [MEDIUM] AP-10: Code Duplication & Dead Code
- **File:** `src/utils.js:2-5`, `src/utils.js:9-15`, `src/utils.js:25`, `src/AppManager.js:2`, `src/AppManager.js:96-99`, `src/AppManager.js:104`, `src/AppManager.js:118-122`
- **Description:**
  - `totalRevenue` (`src/utils.js:10, 25`) is declared, exported, and imported in `src/AppManager.js:2` but never used anywhere.
  - `config.dbUser`, `config.dbPass`, and `config.smtpUser` (`src/utils.js:2-3, 5`) are never referenced anywhere in the codebase.
  - `globalCache` (`src/utils.js:9, 14, 25`) is written to via `logAndCache()` at `src/AppManager.js:59`, but never read anywhere (write-only dead state).
  - `SELECT name, email FROM users WHERE id = ?` (`src/AppManager.js:104`) fetches `email`, which is discarded and never included in the response.
  - The completion/response block (`report.push(courseData); coursesPending--; if (coursesPending === 0) res.json(report);`) is duplicated verbatim at `src/AppManager.js:96-99` and `src/AppManager.js:118-122`.
- **Impact:** Increases cognitive noise, wastes memory/IO, and requires maintaining duplicated control-flow blocks.
- **Recommendation:** Remove all dead variables, unused config fields, unused columns, and the write-only cache; eliminate the duplicated callback-counter completion logic by using a single SQL `LEFT JOIN` query with `async/await`.

### [MEDIUM] AP-11: Missing Input Validation, Raw Console Logging & Inconsistent Responses
- **File:** `src/AppManager.js:29-35`, `src/AppManager.js:45-48`, `src/AppManager.js:60`, `src/AppManager.js:132-135`, `src/app.js:13`, `src/utils.js:13`
- **Description:**
  - **Missing Input Validation:** `POST /api/checkout` (`src/AppManager.js:29-35`) lacks type/format checks on `usr`, `eml` (no email check), `c_id` (not validated as positive integer), `card` (non-string `card` crashes `cc.startsWith("4")` at line 46 with a `TypeError`), and body null-safety (`req.body`). `DELETE /api/users/:id` (`src/AppManager.js:132-135`) does not validate `:id` as a positive integer and never checks `this.changes === 0` to return `404` for nonexistent users.
  - **Raw Console Logging:** Operational logs use scattered `console.log(...)` calls (`src/app.js:13`, `src/AppManager.js:45`, `src/utils.js:13`) instead of a structured logger.
  - **Inconsistent Responses:** Error responses (`src/AppManager.js:35, 38, 41, 48, 51, 55, 70, 84`) and `DELETE /api/users/:id` (`src/AppManager.js:135`) return raw plain text via `res.send("...")`, whereas `POST /api/checkout` success (`line 60`) and `GET /api/admin/financial-report` (`lines 87, 98, 121`) return JSON.
- **Impact:** Malformed requests can trigger unhandled 500 errors or silently succeed on nonexistent IDs; API clients cannot parse responses uniformly; unstructured logs hinder production observability.
- **Recommendation:** Extract reusable validation helpers/middlewares (checking types, email format, positive integer IDs, card string format), introduce a structured logger utility (`src/utils/logger.js`), return consistent JSON responses across all endpoints and error cases, and return `404` when deleting a nonexistent user.

### [LOW] AP-12: Magic Numbers & Hardcoded Literals
- **File:** `src/AppManager.js:19`, `src/AppManager.js:37`, `src/AppManager.js:46-48`, `src/AppManager.js:68`, `src/AppManager.js:108`, `src/utils.js:6`, `src/utils.js:19-22`
- **Description:** Unnamed magic literals are scattered across business logic: approved card prefix `"4"` (`src/AppManager.js:46`), payment status literals `"PAID"` / `"DENIED"` (lines 21, 46, 48, 108), course active flag `1` (lines 19, 37), fallback password `"123456"` (line 68), port `3000` (`src/utils.js:6`), and arbitrary crypto numbers `10000`, `2`, `10` (`src/utils.js:19-22`).
- **Impact:** Obscures business rules and makes policy updates error-prone due to repeated inline literals.
- **Recommendation:** Centralize domain constants (`UPPER_SNAKE_CASE`, e.g., `PAYMENT_STATUS.PAID`, `PAYMENT_STATUS.DENIED`, `APPROVED_CARD_PREFIX`, `COURSE_ACTIVE_FLAG`, `DEFAULT_PORT`, scrypt key length/salt length constants) in `src/config/constants.js` / `src/config/settings.js`.

### [LOW] AP-13: Poor Naming & Shadowing Built-ins
- **File:** `src/AppManager.js:4`, `src/AppManager.js:29-33`, `src/AppManager.js:52`, `src/AppManager.js:89`, `src/AppManager.js:102`, `src/utils.js:12-23`
- **Description:** Cryptic single-letter and abbreviated variable names are used throughout `AppManager.js`: `u`, `e`, `p`, `cid`, `cc` (lines 29–33), `enrId` (line 52), `c` (line 89), and `enr` (line 102). Additionally, `AppManager` and `utils.js` are generic catch-all names, and `logAndCache` / `badCrypto` reflect poor abstraction naming.
- **Impact:** Reduces readability and increases onboarding and code review friction.
- **Recommendation:** Rename variables to explicit domain identifiers (`userName`, `email`, `password`, `courseId`, `cardNumber`, `enrollmentId`, `course`, `enrollment`) while preserving the external JSON request/response contract (`usr`, `eml`, `pwd`, `c_id`, `card`, `enrollment_id`) for backward compatibility.

### [LOW] AP-14: Non-Idiomatic Code Patterns
- **File:** `src/AppManager.js:11-22`, `src/AppManager.js:26`, `src/AppManager.js:29-33`, `src/AppManager.js:43-57`, `src/AppManager.js:68`, `src/AppManager.js:81`, `src/AppManager.js:90`, `src/AppManager.js:132`
- **Description:**
  - Uses legacy `const self = this;` binding workaround (`src/AppManager.js:26`, referenced at lines 54 and 57) combined with mixed `function(err)` and arrow callbacks instead of Promise-based `async/await`.
  - Uses `let` for 12+ variables that are never reassigned (`u`, `e`, `p`, `cid`, `cc`, `processPaymentAndEnroll`, `status`, `enrId`, `hash`, `report`, `courseData`, `id`) instead of `const`.
  - Executes fire-and-forget `this.db.run(...)` calls inside `serialize()` (`src/AppManager.js:11-22`) without returning a Promise or checking errors.
- **Impact:** Noisy, dated JavaScript style that obscures mutability intent and creates subtle async startup bugs.
- **Recommendation:** Modernize to `const` by default, Promise-wrapped `sqlite3` database helpers with `async/await`, and an explicit async bootstrap sequence (`initDatabase()` awaited before `app.listen()`).

```text
================================
Total: 13 findings
================================
```

> **Note on AP-01 (SQL Injection):** All 11 SQL statements in `src/AppManager.js` already use parameterized `?` placeholders and no arbitrary SQL execution endpoint exists, so `AP-01` was verified as clean.
