const express = require('express');
const { asyncHandler } = require('../middlewares/errorHandler');

function createUserRouter(userController) {
    const router = express.Router();

    router.delete(
        '/users/:id',
        asyncHandler((req, res) => userController.deleteUser(req, res)),
    );

    return router;
}

module.exports = createUserRouter;
