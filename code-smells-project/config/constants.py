"""Domain constants, validation limits, and business policy definitions."""

API_VERSION = "1.0.0"

MIN_PRODUCT_NAME_LENGTH = 2
MAX_PRODUCT_NAME_LENGTH = 200
DEFAULT_PRODUCT_CATEGORY = "geral"
VALID_PRODUCT_CATEGORIES = (
    "informatica",
    "moveis",
    "vestuario",
    "geral",
    "eletronicos",
    "livros",
)

ORDER_STATUS_PENDING = "pendente"
ORDER_STATUS_APPROVED = "aprovado"
ORDER_STATUS_SHIPPED = "enviado"
ORDER_STATUS_DELIVERED = "entregue"
ORDER_STATUS_CANCELED = "cancelado"
VALID_ORDER_STATUSES = (
    ORDER_STATUS_PENDING,
    ORDER_STATUS_APPROVED,
    ORDER_STATUS_SHIPPED,
    ORDER_STATUS_DELIVERED,
    ORDER_STATUS_CANCELED,
)

DEFAULT_USER_ROLE = "cliente"
ADMIN_USER_ROLE = "admin"
MIN_PASSWORD_LENGTH = 6
PASSWORD_HASH_METHOD = "pbkdf2:sha256"

# Ordered from highest revenue threshold to lowest: (min_revenue, discount_rate)
DISCOUNT_TIERS = (
    (10000.0, 0.10),
    (5000.0, 0.05),
    (1000.0, 0.02),
)

TOKEN_SALT = "loja-auth-token"
TOKEN_MAX_AGE_SECONDS = 86400
UNKNOWN_PRODUCT_NAME = "Desconhecido"
