const { MIN_CARD_DIGITS } = require('../config/settings');
const { ValidationError } = require('../middlewares/errorHandler');

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function parsePositiveIntId(rawValue, fieldName = 'id') {
    const parsed = Number(rawValue);
    if (!Number.isInteger(parsed) || parsed <= 0 || String(rawValue).trim() === '') {
        throw new ValidationError(`Campo '${fieldName}' deve ser um inteiro positivo`);
    }
    return parsed;
}

function validateCheckoutPayload(body) {
    if (!body || typeof body !== 'object' || Array.isArray(body)) {
        throw new ValidationError('Payload JSON inválido');
    }

    const rawUserName = body.usr;
    const rawEmail = body.eml;
    const rawPassword = body.pwd;
    const rawCourseId = body.c_id;
    const rawCardNumber = body.card;

    if (typeof rawUserName !== 'string' || rawUserName.trim().length === 0) {
        throw new ValidationError("Campo 'usr' é obrigatório e deve ser uma string não vazia");
    }

    if (typeof rawEmail !== 'string' || !EMAIL_PATTERN.test(rawEmail.trim())) {
        throw new ValidationError("Campo 'eml' é obrigatório e deve ser um email válido");
    }

    if (rawPassword !== undefined && (typeof rawPassword !== 'string' || rawPassword.length === 0)) {
        throw new ValidationError("Campo 'pwd' deve ser uma string não vazia quando informado");
    }

    const courseId = parsePositiveIntId(rawCourseId, 'c_id');

    if (typeof rawCardNumber !== 'string') {
        throw new ValidationError("Campo 'card' é obrigatório e deve ser uma string");
    }

    const normalizedCard = rawCardNumber.replace(/[\s-]/g, '');
    if (!/^\d+$/.test(normalizedCard) || normalizedCard.length < MIN_CARD_DIGITS) {
        throw new ValidationError("Campo 'card' deve conter apenas dígitos válidos");
    }

    return {
        userName: rawUserName.trim(),
        email: rawEmail.trim().toLowerCase(),
        password: rawPassword,
        courseId,
        cardNumber: normalizedCard,
    };
}

module.exports = {
    parsePositiveIntId,
    validateCheckoutPayload,
};
