const { logger } = require('../utils/logger');

class AppError extends Error {
    constructor(message, statusCode = 500) {
        super(message);
        this.name = this.constructor.name;
        this.statusCode = statusCode;
        Error.captureStackTrace(this, this.constructor);
    }
}

class ValidationError extends AppError {
    constructor(message = 'Requisição inválida') {
        super(message, 400);
    }
}

class NotFoundError extends AppError {
    constructor(message = 'Recurso não encontrado') {
        super(message, 404);
    }
}

class ConflictError extends AppError {
    constructor(message = 'Conflito de recurso') {
        super(message, 409);
    }
}

function asyncHandler(handler) {
    return (req, res, next) => {
        Promise.resolve(handler(req, res, next)).catch(next);
    };
}

function notFoundHandler(req, res, next) {
    next(new NotFoundError('Rota não encontrada'));
}

function errorHandler(err, req, res, _next) {
    if (err instanceof SyntaxError && err.status === 400 && 'body' in err) {
        return res.status(400).json({ error: 'JSON malformado no corpo da requisição' });
    }

    if (err instanceof AppError && err.statusCode < 500) {
        return res.status(err.statusCode).json({ error: err.message });
    }

    logger.error('Unhandled application error', {
        method: req.method,
        path: req.originalUrl,
        errorName: err && err.name ? err.name : 'Error',
        errorMessage: err && err.message ? err.message : 'Unknown error',
    });

    return res.status(500).json({ error: 'Erro interno do servidor' });
}

module.exports = {
    AppError,
    ValidationError,
    NotFoundError,
    ConflictError,
    asyncHandler,
    notFoundHandler,
    errorHandler,
};
