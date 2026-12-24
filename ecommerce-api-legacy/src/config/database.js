const sqlite3Base = require('sqlite3');
const {
    PAYMENT_STATUS,
    SEED_COURSES,
    SEED_USER,
} = require('./settings');
const { hashPassword } = require('../utils/crypto');

class Database {
    constructor({ dbPath, dbVerbose = false, seedUserPassword }) {
        const sqlite3 = dbVerbose ? sqlite3Base.verbose() : sqlite3Base;
        this.dbPath = dbPath;
        this.seedUserPassword = seedUserPassword;
        this.connection = new sqlite3.Database(this.dbPath);
        this._txQueue = Promise.resolve();
    }

    run(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.connection.run(sql, params, function onRun(err) {
                if (err) return reject(err);
                return resolve({ lastID: this.lastID, changes: this.changes });
            });
        });
    }

    get(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.connection.get(sql, params, (err, row) => {
                if (err) return reject(err);
                return resolve(row || null);
            });
        });
    }

    all(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.connection.all(sql, params, (err, rows) => {
                if (err) return reject(err);
                return resolve(rows || []);
            });
        });
    }

    transaction(callback) {
        const execute = async () => {
            await this.run('BEGIN TRANSACTION');
            try {
                const result = await callback();
                await this.run('COMMIT');
                return result;
            } catch (err) {
                try {
                    await this.run('ROLLBACK');
                } catch (_rollbackErr) {
                    // Transaction already rolled back or closed
                }
                throw err;
            }
        };

        const next = this._txQueue.then(execute, execute);
        this._txQueue = next.catch(() => {});
        return next;
    }

    async initialize() {
        await this.run('PRAGMA foreign_keys = ON');

        await this.run(`
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                pass TEXT NOT NULL
            )
        `);

        await this.run(`
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                price REAL NOT NULL,
                active INTEGER NOT NULL DEFAULT 1
            )
        `);

        await this.run(`
            CREATE TABLE IF NOT EXISTS enrollments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                course_id INTEGER NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
            )
        `);

        await this.run(`
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                enrollment_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY (enrollment_id) REFERENCES enrollments(id) ON DELETE CASCADE
            )
        `);

        await this.run(`
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        `);

        await this.seedIfEmpty();
    }

    async seedIfEmpty() {
        const existingCourses = await this.get('SELECT COUNT(*) AS count FROM courses');
        if (existingCourses && existingCourses.count > 0) {
            return;
        }

        const hashedSeedPassword = hashPassword(this.seedUserPassword);

        await this.transaction(async () => {
            const userResult = await this.run(
                'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
                [SEED_USER.name, SEED_USER.email, hashedSeedPassword],
            );

            const placeholders = SEED_COURSES.map(() => '(?, ?, ?)').join(', ');
            const courseValues = SEED_COURSES.flatMap((course) => [
                course.title,
                course.price,
                course.active,
            ]);

            await this.run(
                `INSERT INTO courses (title, price, active) VALUES ${placeholders}`,
                courseValues,
            );

            const firstCourse = await this.get(
                'SELECT id, price FROM courses WHERE title = ?',
                [SEED_COURSES[0].title],
            );

            const enrollmentResult = await this.run(
                'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)',
                [userResult.lastID, firstCourse.id],
            );

            await this.run(
                'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)',
                [enrollmentResult.lastID, firstCourse.price, PAYMENT_STATUS.PAID],
            );
        });
    }

    close() {
        return new Promise((resolve, reject) => {
            this.connection.close((err) => {
                if (err) return reject(err);
                return resolve();
            });
        });
    }
}

module.exports = Database;
