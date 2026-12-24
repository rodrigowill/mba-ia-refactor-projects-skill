const { COURSE_ACTIVE_FLAG } = require('../config/settings');

class CourseModel {
    constructor(db) {
        this.db = db;
    }

    async findActiveById(courseId) {
        return this.db.get(
            'SELECT id, title, price, active FROM courses WHERE id = ? AND active = ?',
            [courseId, COURSE_ACTIVE_FLAG],
        );
    }
}

module.exports = CourseModel;
