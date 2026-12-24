const { CARD_MASK_VISIBLE_DIGITS } = require('../config/settings');

function formatEntry(level, message, meta = {}) {
    const entry = {
        timestamp: new Date().toISOString(),
        level,
        message,
        ...meta,
    };
    return JSON.stringify(entry);
}

const logger = Object.freeze({
    info(message, meta) {
        process.stdout.write(`${formatEntry('INFO', message, meta)}\n`);
    },
    warn(message, meta) {
        process.stderr.write(`${formatEntry('WARN', message, meta)}\n`);
    },
    error(message, meta) {
        process.stderr.write(`${formatEntry('ERROR', message, meta)}\n`);
    },
});

function maskCardNumber(cardNumber) {
    const digitsOnly = String(cardNumber).replace(/\D/g, '');
    const visibleSuffix = digitsOnly.slice(-CARD_MASK_VISIBLE_DIGITS);
    return `****${visibleSuffix}`;
}

module.exports = {
    logger,
    maskCardNumber,
};
