const express = require('express');
const { settings } = require('./config/settings');
const Database = require('./config/database');
const UserModel = require('./models/userModel');
const CourseModel = require('./models/courseModel');
const EnrollmentModel = require('./models/enrollmentModel');
const PaymentModel = require('./models/paymentModel');
const AuditLogModel = require('./models/auditLogModel');
const ReportModel = require('./models/reportModel');
const CheckoutController = require('./controllers/checkoutController');
const ReportController = require('./controllers/reportController');
const UserController = require('./controllers/userController');
const createApiRouter = require('./routes');
const { requestLogger } = require('./middlewares/requestLogger');
const { notFoundHandler, errorHandler } = require('./middlewares/errorHandler');
const { logger } = require('./utils/logger');

async function createApp(appSettings = settings) {
    const db = new Database({
        dbPath: appSettings.dbPath,
        dbVerbose: appSettings.dbVerbose,
        seedUserPassword: appSettings.seedUserPassword,
    });

    await db.initialize();

    const userModel = new UserModel(db);
    const courseModel = new CourseModel(db);
    const enrollmentModel = new EnrollmentModel(db);
    const paymentModel = new PaymentModel(db);
    const auditLogModel = new AuditLogModel(db);
    const reportModel = new ReportModel(db);

    const checkoutController = new CheckoutController({
        db,
        courseModel,
        userModel,
        enrollmentModel,
        paymentModel,
        auditLogModel,
    });
    const reportController = new ReportController({ reportModel });
    const userController = new UserController({ userModel });

    const app = express();
    app.use(express.json());
    app.use(requestLogger);

    app.use('/api', createApiRouter({
        checkoutController,
        reportController,
        userController,
    }));

    app.use(notFoundHandler);
    app.use(errorHandler);

    return { app, db };
}

async function startServer(appSettings = settings) {
    const { app, db } = await createApp(appSettings);

    const server = app.listen(appSettings.port, () => {
        logger.info('LMS API server started', {
            port: appSettings.port,
            env: appSettings.env,
        });
    });

    const shutdown = async (signal) => {
        logger.info('Shutting down server', { signal });
        server.close(async () => {
            try {
                await db.close();
            } finally {
                process.exit(0);
            }
        });
    };

    process.on('SIGINT', () => shutdown('SIGINT'));
    process.on('SIGTERM', () => shutdown('SIGTERM'));

    return { app, db, server };
}

if (require.main === module) {
    startServer().catch((err) => {
        logger.error('Failed to start server', { errorMessage: err.message });
        process.exit(1);
    });
}

module.exports = { createApp, startServer };
