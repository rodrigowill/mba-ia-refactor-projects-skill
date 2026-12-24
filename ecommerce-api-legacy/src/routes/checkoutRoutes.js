const express = require('express');
const { asyncHandler } = require('../middlewares/errorHandler');

function createCheckoutRouter(checkoutController) {
    const router = express.Router();

    router.post(
        '/checkout',
        asyncHandler((req, res) => checkoutController.processCheckout(req, res)),
    );

    return router;
}

module.exports = createCheckoutRouter;
