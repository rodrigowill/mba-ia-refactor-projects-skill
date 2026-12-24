const crypto = require('crypto');

const DEFAULT_PORT = 3000;
const DEFAULT_DB_PATH = ':memory:';
const COURSE_ACTIVE_FLAG = 1;
const APPROVED_CARD_PREFIX = '4';
const UNKNOWN_STUDENT_NAME = 'Unknown';
const MIN_CARD_DIGITS = 4;
const CARD_MASK_VISIBLE_DIGITS = 4;

const PAYMENT_STATUS = Object.freeze({
    PAID: 'PAID',
    DENIED: 'DENIED',
});

const CRYPTO_CONFIG = Object.freeze({
    SALT_BYTES: 16,
    KEY_LENGTH: 64,
    ENCODING: 'hex',
});

const SEED_COURSES = Object.freeze([
    Object.freeze({ title: 'Clean Architecture', price: 997.00, active: COURSE_ACTIVE_FLAG }),
    Object.freeze({ title: 'Docker', price: 497.00, active: COURSE_ACTIVE_FLAG }),
]);

const SEED_USER = Object.freeze({
    name: 'Leonan',
    email: 'leonan@fullcycle.com.br',
});

const settings = Object.freeze({
    env: process.env.NODE_ENV || 'development',
    port: Number(process.env.PORT) || DEFAULT_PORT,
    dbPath: process.env.DB_PATH || DEFAULT_DB_PATH,
    dbVerbose: process.env.DB_VERBOSE === 'true',
    paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '',
    seedUserPassword: process.env.SEED_USER_PASSWORD || crypto.randomBytes(CRYPTO_CONFIG.SALT_BYTES).toString(CRYPTO_CONFIG.ENCODING),
});

module.exports = {
    settings,
    DEFAULT_PORT,
    DEFAULT_DB_PATH,
    COURSE_ACTIVE_FLAG,
    APPROVED_CARD_PREFIX,
    UNKNOWN_STUDENT_NAME,
    MIN_CARD_DIGITS,
    CARD_MASK_VISIBLE_DIGITS,
    PAYMENT_STATUS,
    CRYPTO_CONFIG,
    SEED_COURSES,
    SEED_USER,
};
