const express = require('express');
const createCheckoutRouter = require('./checkoutRoutes');
const createReportRouter = require('./reportRoutes');
const createUserRouter = require('./userRoutes');

function createApiRouter({ checkoutController, reportController, userController }) {
    const router = express.Router();

    router.use(createCheckoutRouter(checkoutController));
    router.use(createReportRouter(reportController));
    router.use(createUserRouter(userController));

    return router;
}

module.exports = createApiRouter;
