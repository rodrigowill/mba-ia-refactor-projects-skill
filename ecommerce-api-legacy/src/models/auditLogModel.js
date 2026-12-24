class AuditLogModel {
    constructor(db) {
        this.db = db;
    }

    async create(action) {
        const result = await this.db.run(
            "INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))",
            [action],
        );
        return {
            id: result.lastID,
            action,
        };
    }
}

module.exports = AuditLogModel;
