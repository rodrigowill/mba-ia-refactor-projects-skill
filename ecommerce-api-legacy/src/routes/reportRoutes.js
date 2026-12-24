const express = require('express');
const { asyncHandler } = require('../middlewares/errorHandler');

function createReportRouter(reportController) {
    const router = express.Router();

    router.get(
        '/admin/financial-report',
        asyncHandler((req, res) => reportController.getFinancialReport(req, res)),
    );

    return router;
}

module.exports = createReportRouter;
