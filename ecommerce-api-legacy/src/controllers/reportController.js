const {
    PAYMENT_STATUS,
    UNKNOWN_STUDENT_NAME,
} = require('../config/settings');

class ReportController {
    constructor({ reportModel }) {
        this.reportModel = reportModel;
    }

    async getFinancialReport(_req, res) {
        const rows = await this.reportModel.getFinancialReportRows();
        const coursesMap = new Map();

        for (const row of rows) {
            if (!coursesMap.has(row.course_id)) {
                coursesMap.set(row.course_id, {
                    course: row.course_title,
                    revenue: 0,
                    students: [],
                });
            }

            if (row.enrollment_id !== null) {
                const courseSummary = coursesMap.get(row.course_id);
                const paidAmount = row.payment_amount !== null ? Number(row.payment_amount) : 0;

                if (row.payment_status === PAYMENT_STATUS.PAID) {
                    courseSummary.revenue += paidAmount;
                }

                courseSummary.students.push({
                    student: row.student_name || UNKNOWN_STUDENT_NAME,
                    paid: paidAmount,
                });
            }
        }

        return res.status(200).json(Array.from(coursesMap.values()));
    }
}

module.exports = ReportController;
