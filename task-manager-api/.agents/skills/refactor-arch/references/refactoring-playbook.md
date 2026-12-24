# Refactoring Playbook (Phase 3)

Concrete before/after transformation patterns mapped to the Anti-Patterns Catalog, plus the mandatory **Phase 3 Validation Protocol**.

---

## Pattern 1: SQL Injection → Parameterized Queries (`AP-01`)

**Before (Python — vulnerable concatenation):**
```python
cursor.execute("SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'")
```

**After (Python — parameterized placeholders):**
```python
cursor.execute("SELECT id, nome, email, senha, tipo FROM usuarios WHERE email = ?", (email,))
```

**Before (Dynamic search with concatenation):**
```python
if termo:
    query += " AND nome LIKE '%" + termo + "%'"
cursor.execute(query)
```

**After (Dynamic query with parameter list):**
```python
params = []
if termo:
    query += " AND (nome LIKE ? OR descricao LIKE ?)"
    like_term = f"%{termo}%"
    params.extend([like_term, like_term])
cursor.execute(query, params)
```

---

## Pattern 2: Hardcoded Credentials & Secret Leaks → Config Module (`AP-02`)

**Before (Python / Node.js):**
```python
app.config["SECRET_KEY"] = "hardcoded-secret-key"
```
```js
const config = { dbPass: "hardcoded-db-pass", apiKey: "live_api_key_example" };
```

**After (`config/settings.py` / `src/config/settings.js`):**
```python
import os

class Settings:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-in-production")
    DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    DATABASE_PATH = os.environ.get("DATABASE_PATH", "app.db")
```
```js
const settings = {
    port: Number(process.env.PORT) || 3000,
    dbPath: process.env.DB_PATH || ':memory:',
    apiKey: process.env.API_KEY || 'dev-placeholder-key',
};
module.exports = settings;
```
Also strip `password`/`senha` from `to_dict()` / `SELECT` projections and never log credit cards or secrets.

---

## Pattern 3: God Class / God Module → Domain-Separated MVC (`AP-03`)

**Before:**
- Single monolithic God Class or God Module handling DB setup, multiple business domains, payment/report processing, and HTTP routing in one file.

**After:**
- Split by **layer** and **domain**:
  - `models/user_model.py`, `models/product_model.py`, `models/order_model.py`
  - `controllers/user_controller.py`, `controllers/product_controller.py`, `controllers/order_controller.py`
  - `views/user_routes.py`, `views/product_routes.py`, `views/order_routes.py`
  - `app.py` registers blueprints/routers and error middleware only.

---

## Pattern 4: Weak/Custom Crypto & Broken Auth → Standard Secure Hashing (`AP-04`)

**Before (Weak MD5 / Homegrown Base64 loop):**
```python
self.password = hashlib.md5(pwd.encode()).hexdigest()
```
```js
function customHash(pwd) {
    let hash = "";
    for (let i = 0; i < 1000; i++) hash += Buffer.from(pwd).toString('base64').substring(0, 2);
    return hash.substring(0, 10);
}
```

**After (Built-in / Bundled secure hashing — zero new dependencies):**
```python
from werkzeug.security import generate_password_hash, check_password_hash

def hash_password(password: str) -> str:
    return generate_password_hash(password)

def verify_password(password_hash: str, password: str) -> bool:
    return check_password_hash(password_hash, password)
```
```js
const crypto = require('crypto');

function hashPassword(password) {
    const salt = crypto.randomBytes(16).toString('hex');
    const derived = crypto.scryptSync(password, salt, 64).toString('hex');
    return `${salt}:${derived}`;
}

function verifyPassword(password, storedHash) {
    const [salt, key] = storedHash.split(':');
    const derived = crypto.scryptSync(password, salt, 64);
    return crypto.timingSafeEqual(Buffer.from(key, 'hex'), derived);
}
```
For login tokens without adding external JWT libraries, use signed tokens (e.g., `itsdangerous` bundled with Flask, or HMAC-SHA256 signed tokens using `SECRET_KEY`).
**Important:** Never use unsalted `sha256` or `md5` for passwords, and hash **seed** user passwords too (never insert plaintext passwords in `init_db`).

---

## Pattern 5: Fat Routes → Thin Routes + Controllers + Models (`AP-05`)

**Before (Route doing validation, DB queries, and business logic):**
```python
@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'error': 'Task não encontrada'}), 404
    # ... 20 lines of manual overdue calculation ...
```

**After (Thin route delegating to controller):**
```python
# routes/task_routes.py (View/Route layer)
@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    return task_controller.get_task(task_id)

# controllers/item_controller.py (Controller layer)
def get_item(item_id: int):
    item = db.session.get(Item, item_id)
    if not item:
        raise NotFoundError('Item not found')
    data = item.to_dict()
    data['expired'] = item.is_expired()
    return jsonify(data), 200
```

---

## Pattern 6: Mutable Global State → Scoped DB / Dependency Injection (`AP-06`)

**Before (Python global sqlite3 connection):**
```python
db_connection = None
def get_db():
    global db_connection
    if db_connection is None:
        db_connection = sqlite3.connect(db_path, check_same_thread=False)
    return db_connection
```

**After (Flask request-scoped `g` + teardown):**
```python
from flask import g
import sqlite3

def get_db():
    if "db" not in g:
        conn = sqlite3.connect(Settings.DATABASE_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        g.db = conn
    return g.db

def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()
```

In Node.js, inject the `db` repository/client into models/controllers instead of using module-level mutable caches or counters.

---

## Pattern 7: Callback Hell & Bare `except:` → `async/await` + Error Middleware (`AP-07`)

**Before (Node.js nested callbacks):**
```js
this.db.get("SELECT ...", [cid], (err, course) => {
    this.db.get("SELECT ...", [e], (err, user) => {
        this.db.run("INSERT ...", [...], function(err) { ... });
    });
});
```

**After (Promisified DB wrapper + `async/await` + centralized error middleware):**
```js
// src/config/database.js
const run = (db, sql, params = []) =>
    new Promise((resolve, reject) => {
        db.run(sql, params, function (err) {
            if (err) return reject(err);
            resolve({ lastID: this.lastID, changes: this.changes });
        });
    });

// src/middlewares/errorHandler.js
function errorHandler(err, req, res, next) {
    const status = err.statusCode || 500;
    const message = status >= 500 ? 'Internal server error' : err.message;
    console.error(`[ERROR] ${req.method} ${req.path}:`, err.message);
    res.status(status).json({ error: message });
}
```

In Python/Flask, define custom exception classes (`AppError`, `ValidationError`, `NotFoundError`, `ConflictError`) and register `@app.errorhandler(AppError)`, `@app.errorhandler(HTTPException)` (from `werkzeug.exceptions` — **critical** so 404/405 errors are NOT turned into 500 by `@app.errorhandler(Exception)`!), and `@app.errorhandler(Exception)` in `middlewares/error_handler.py`. Replace every bare `except:` with specific exceptions and proper logging.

---

## Pattern 8: Deprecated APIs → Modern Equivalents (`AP-08`)

**Before (Python 3.12+ & SQLAlchemy 2.0+ deprecated calls):**
```python
created_at = db.Column(db.DateTime, default=datetime.utcnow)
user = User.query.get(user_id)
```

**After (Modern equivalents):**
```python
from datetime import datetime, timezone

def utc_now():
    return datetime.now(timezone.utc)

created_at = db.Column(db.DateTime(timezone=True), default=utc_now)
user = db.session.get(User, user_id)
```
*(Note: When comparing `due_date` stored as naive UTC in SQLite with `utc_now()`, normalize timezone awareness consistently so comparisons never raise `TypeError: can't compare offset-naive and offset-aware datetimes`.)*

**Before (Node.js / Express deprecated calls):**
```js
const buf = new Buffer(str);
res.send(400, "Bad Request");
```

**After:**
```js
const buf = Buffer.from(str, 'utf8');
res.status(400).json({ error: 'Bad Request' });
```

---

## Pattern 9: N+1 Queries & Orphan Records → JOINs / Eager Loading & Cascade Delete (`AP-09`)

**Before (N+1 queries in loop):**
```python
for order in orders:
    inner_cursor.execute("SELECT * FROM order_items WHERE order_id = ?", (order["id"],))
    for item in items:
        item_cursor.execute("SELECT name FROM products WHERE id = ?", (item["product_id"],))
```

**After (Single JOIN query grouped in memory):**
```sql
SELECT o.id, o.user_id, o.status, o.total, o.created_at,
       oi.product_id, oi.quantity, oi.unit_price, p.name AS product_name
FROM orders o
LEFT JOIN order_items oi ON oi.order_id = o.id
LEFT JOIN products p ON p.id = oi.product_id
```

**After (SQLAlchemy eager loading):**
```python
from sqlalchemy.orm import joinedload
tasks = db.session.query(Task).options(joinedload(Task.user), joinedload(Task.category)).all()
```

**After (Referential integrity in BOTH DDL and connection):**
In raw SQL (`sqlite3`), enabling `PRAGMA foreign_keys = ON` alone has **no effect** unless the table DDL declares `FOREIGN KEY` constraints! Always add explicit `FOREIGN KEY (...) REFERENCES ... ON DELETE CASCADE` (or delete child records inside a transaction) in `CREATE TABLE` definitions:
```sql
CREATE TABLE IF NOT EXISTS pedidos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL,
    status TEXT DEFAULT 'pendente',
    total REAL,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
);
```

---

## Pattern 10: Code Duplication, Validation & Magic Numbers (`AP-10`, `AP-11`, `AP-12`, `AP-13`, `AP-14`)

- Extract duplicated validation logic into dedicated validator helpers (e.g., `validate_resource_payload()`).
- Replace repeated domain checks with existing entity/model helper methods.
- Replace unexplained magic numbers (pricing thresholds, discount rates, length bounds, status enums) with named `UPPER_SNAKE_CASE` constants in `config/settings` or domain modules (e.g., `DISCOUNT_TIERS`, `MIN_NAME_LENGTH`, `MAX_NAME_LENGTH`, `VALID_STATUSES`).
- Replace cryptic or numbered variable names (`u`, `e`, `p`, `d`, `cur2`, `tmp1`) with clear, descriptive identifiers.
- Remove all unused imports and dead modules.
- Use `logging.getLogger(__name__)` in Python and structured `console.info/error` helper in Node.js.

---

## Phase 3 Self-Audit & Validation Protocol (Mandatory)

After completing all refactoring edits, you MUST run a **Self-Audit** and **Live Validation** before finishing:

### Step A — Post-Refactoring Self-Audit (Evidence-Based Code Inspection)
**Do NOT tick these mentally — inspect the actual refactored files before proceeding to Step B.** Never claim an anti-pattern was fixed unless you verified it in the code:
1. **Zero N+1 loops (even with `async/await`):** Inspect every `for` / `while` / `.forEach` loop in `models/`, `controllers/`, and `services/`. Converting nested callbacks to `for (...) { await Model.find...() }` is **still N+1** — replace it with a single `LEFT JOIN` / `IN (...)` query or ORM `joinedload`.
2. **Zero DB access in Routes / Entry Point:** Confirm no file in `routes/` / `views/` or `app.py` / `src/app.js` executes DB queries directly (including `/health` and `/admin/*`).
3. **Centralized Error Handling Actually Used (and 404/405 preserved):** Confirm controllers do NOT catch unexpected exceptions just to return raw internal errors with status 500 (e.g., `except Exception as e: return ... str(e), 500` or `catch (err) { res.status(500).send(err.message) }`). In Flask, confirm `werkzeug.exceptions.HTTPException` is handled separately so 404/405 never become 500.
4. **Referential Integrity Complete:** Confirm `FOREIGN KEY (...) REFERENCES ...` exists in table DDL / ORM models (plus `PRAGMA foreign_keys = ON` on SQLite connections) and parent deletions clean up or cascade child records safely.
5. **Security & State Cleanup Complete:** Confirm zero unsalted `sha256`/`md5` password hashes (including seed data), zero secrets/API keys printed in logs, zero mutable module-level global caches/counters, and positive-integer validation on numeric route `:id` parameters.
6. **Zero Magic Numbers, Cryptic Names & Dead/Legacy Files:** Confirm thresholds/rates/limits are named constants, cryptic/numbered variables are renamed to descriptive identifiers, and **all obsolete monolithic files** are **deleted** once migrated.
7. **Every Phase 2 Finding Traced:** Verify each `AP-XX` from Phase 2 against the actual file that fixed it; fix any remaining gap before Step B.

### Step B — Live Boot & Endpoint Validation
1. **Syntax & Import Check:** Verify the app compiles/loads with zero import or syntax errors.
2. **Application Boot:** Start the server (using the project's actual runtime — e.g., virtual env / `python3 app.py` or `node src/app.js` on a test port if needed) and confirm it boots cleanly without tracebacks or unhandled rejections.
3. **Endpoint Smoke Tests:** Exercise the original endpoints (GET, POST, PUT, DELETE, and error cases like 400/404) using `curl` or a quick test script (Flask `test_client()` / HTTP requests against the running server) and verify:
   - Status codes and JSON structures match the original contract.
   - No passwords or secrets are leaked in responses.
   - Database writes, reads, updates, and deletes succeed cleanly.
4. **Clean Up:** Stop any temporary test server processes and remove temporary test artifacts/databases (e.g., temporary `test_*.db` or ad-hoc test scripts not meant to be left behind, unless tests are intentionally part of the project).
5. **Final Output Summary:** Print the Phase 3 summary strictly in this format:

```text
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<ASCII directory tree of the refactored project>

## Key Improvements
- <Bulleted list of resolved CRITICAL/HIGH/MEDIUM/LOW findings mapped to AP-XX IDs>

## Validation
  ✓ Application boots without errors
  ✓ All endpoints respond correctly (<N>/<N> verified)
  ✓ Zero CRITICAL/HIGH/MEDIUM/LOW anti-patterns remaining
================================
```
