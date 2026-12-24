const crypto = require('crypto');
const { CRYPTO_CONFIG } = require('../config/settings');

function hashPassword(password) {
    const salt = crypto.randomBytes(CRYPTO_CONFIG.SALT_BYTES).toString(CRYPTO_CONFIG.ENCODING);
    const derivedKey = crypto
        .scryptSync(password, salt, CRYPTO_CONFIG.KEY_LENGTH)
        .toString(CRYPTO_CONFIG.ENCODING);
    return `${salt}:${derivedKey}`;
}

function verifyPassword(password, storedHash) {
    if (typeof storedHash !== 'string' || !storedHash.includes(':')) {
        return false;
    }

    const [salt, storedKeyHex] = storedHash.split(':');
    if (!salt || !storedKeyHex) {
        return false;
    }

    const derivedBuffer = crypto.scryptSync(password, salt, CRYPTO_CONFIG.KEY_LENGTH);
    const storedKeyBuffer = Buffer.from(storedKeyHex, CRYPTO_CONFIG.ENCODING);

    if (derivedBuffer.length !== storedKeyBuffer.length) {
        return false;
    }

    return crypto.timingSafeEqual(storedKeyBuffer, derivedBuffer);
}

module.exports = {
    hashPassword,
    verifyPassword,
};
