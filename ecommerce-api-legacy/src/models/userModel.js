class UserModel {
    constructor(db) {
        this.db = db;
    }

    async findByEmail(email) {
        return this.db.get(
            'SELECT id, name, email FROM users WHERE email = ?',
            [email],
        );
    }

    async create({ name, email, passwordHash }) {
        const result = await this.db.run(
            'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
            [name, email, passwordHash],
        );
        return {
            id: result.lastID,
            name,
            email,
        };
    }

    async deleteById(userId) {
        const result = await this.db.run(
            'DELETE FROM users WHERE id = ?',
            [userId],
        );
        return result.changes;
    }
}

module.exports = UserModel;
