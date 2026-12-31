"""Define the supported values for utility.

Import Utility from constants.layer.utility.

Class:
    Utility: Define the supported values for utility.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.layer.utility import Utility
    >>> hasattr(Utility, "FEATURE")
    True
"""

from typing import Final

from constants.layer.abstraction import ILayerConstant


class Utility(ILayerConstant):
    """Define the supported values for utility.

    Attributes:
        FEATURE (str): Named value for feature.
        DEVICE_HMAC (str): Named value for device hmac.
        UPLOAD_CLAIMS (str): Named value for upload claims.
        DOCUMENT_SCANNER (str): Named value for document scanner.
        KEY (Final[str]): Named value for key.
        AGENT_TOOL (Final[str]): Named value for agent tool.
        ALPHABETIC_OTP (Final[str]): Named value for alphabetic otp.
        ALPHANUMERIC_OTP (Final[str]): Named value for alphanumeric otp.
        AZURE_OPENAI_LLM (Final[str]): Named value for azure openai llm.
        BLACKLIST (Final[str]): Named value for blacklist.
        BROTLI (Final[str]): Brotli provider.
        GZIP (Final[str]): Gzip provider.
        ZSTD (Final[str]): Zstandard provider.
        PAYLOAD_COMPRESSION (Final[str]): Negotiated response compressor.
        BYTES (Final[str]): Named value for bytes.
        CLAUDE_LLM (Final[str]): Named value for claude llm.
        CRYPTO (Final[str]): Named value for crypto.
        DEEPSEEK_LLM (Final[str]): Named value for deepseek llm.
        DIGIT_OTP (Final[str]): Named value for digit otp.
        ECDH (Final[str]): Named value for ecdh.
        ENV (Final[str]): Named value for env.
        RESILIENT_READ (Final[str]): Bind one dependency retry policy.
        REQUEST_BUDGET (Final[str]): Apply request deadlines and admission limits.
        ACCESS_CACHE (Final[str]): Scope cached tasks by authorization context.
        EXPORT (Final[str]): Write bounded files from tabular relations.
        LOCAL_CACHE (Final[str]): Coalesce immutable results in synchronous code.
        FAKER (Final[str]): Named value for faker.
        FALLBACK_LLM (Final[str]): Named value for fallback llm.
        FERNET_CRYPTO (Final[str]): Named value for fernet crypto.
        GEMINI_LLM (Final[str]): Named value for gemini llm.
        GLM_LLM (Final[str]): Named value for glm llm.
        GROK_LLM (Final[str]): Named value for grok llm.
        HASHING (Final[str]): Named value for hashing.
        HEX_OTP (Final[str]): Named value for hex otp.
        HMAC (Final[str]): Named value for hmac.
        JWT (Final[str]): Named value for jwt.
        HEROGPU_LLM (Final[str]): Named value for herogpu llm.
        KIMI_LLM (Final[str]): Named value for kimi llm.
        MASTER_KEY (Final[str]): Named value for master key.
        MESSAGING_SLACK (Final[str]): Named value for messaging slack.
        MESSAGING_TEAMS (Final[str]): Named value for messaging teams.
        MESSAGING_TELEGRAM (Final[str]): Named value for messaging telegram.
        MESSAGING_WHATSAPP (Final[str]): Named value for messaging whatsapp.
        MINIMAX_LLM (Final[str]): Named value for minimax llm.
        MONGO_DATABASE (Final[str]): Named value for mongo database.
        NVIDIA_LLM (Final[str]): Named value for nvidia llm.
        OPENAI_LLM (Final[str]): Named value for openai llm.
        OPENROUTER_LLM (Final[str]): Named value for openrouter llm.
        PASSPHRASE_OTP (Final[str]): Named value for passphrase otp.
        PAYMENT_RAZORPAY (Final[str]): Named value for payment razorpay.
        PAYMENT_STRIPE (Final[str]): Named value for payment stripe.
        POSTGRES_DATABASE (Final[str]): Named value for postgres database.
        REDIS (Final[str]): Named value for redis.
        SENDGRID_EMAIL (Final[str]): Named value for sendgrid email.
        SMS (Final[str]): Named value for sms.
        SMTP_EMAIL (Final[str]): Named value for smtp email.
        SQS (Final[str]): Named value for sqs.
        STORAGE_S3 (Final[str]): Named value for storage s3.
        URN (Final[str]): Named value for urn.
        VALIDATION (Final[str]): Named value for validation.
        VERCEL_GATEWAY_LLM (Final[str]): Named value for vercel gateway llm.
        WEBHOOK (Final[str]): Named value for webhook.
        XIAOMI_LLM (Final[str]): Named value for xiaomi llm.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.layer.utility import Utility
        >>> hasattr(Utility, "FEATURE")
        True
    """

    FEATURE = "FEATURE"

    DEVICE_HMAC = "DEVICE_HMAC"
    UPLOAD_CLAIMS = "UPLOAD_CLAIMS"
    DOCUMENT_SCANNER = "DOCUMENT_SCANNER"

    KEY: Final[str] = "KEY"
    AGENT_TOOL: Final[str] = "AGENT_TOOL"
    ALPHABETIC_OTP: Final[str] = "ALPHABETIC_OTP"
    ALPHANUMERIC_OTP: Final[str] = "ALPHANUMERIC_OTP"
    AZURE_OPENAI_LLM: Final[str] = "AZURE_OPENAI_LLM"
    BLACKLIST: Final[str] = "BLACKLIST"
    BROTLI: Final[str] = "BROTLI"
    GZIP: Final[str] = "GZIP"
    ZSTD: Final[str] = "ZSTD"
    PAYLOAD_COMPRESSION: Final[str] = "PAYLOAD_COMPRESSION"
    BYTES: Final[str] = "BYTES"
    CLAUDE_LLM: Final[str] = "CLAUDE_LLM"
    CRYPTO: Final[str] = "CRYPTO"
    DEEPSEEK_LLM: Final[str] = "DEEPSEEK_LLM"
    DIGIT_OTP: Final[str] = "DIGIT_OTP"
    ECDH: Final[str] = "ECDH"
    ENV: Final[str] = "ENV"
    RESILIENT_READ: Final[str] = "RESILIENT_READ"
    REQUEST_BUDGET: Final[str] = "REQUEST_BUDGET"
    ACCESS_CACHE: Final[str] = "ACCESS_CACHE"
    EXPORT: Final[str] = "EXPORT"
    LOCAL_CACHE: Final[str] = "LOCAL_CACHE"
    FAKER: Final[str] = "FAKER"
    FALLBACK_LLM: Final[str] = "FALLBACK_LLM"
    FERNET_CRYPTO: Final[str] = "FERNET_CRYPTO"
    GEMINI_LLM: Final[str] = "GEMINI_LLM"
    GLM_LLM: Final[str] = "GLM_LLM"
    GROK_LLM: Final[str] = "GROK_LLM"
    HASHING: Final[str] = "HASHING"
    HEX_OTP: Final[str] = "HEX_OTP"
    HMAC: Final[str] = "HMAC"
    JWT: Final[str] = "JWT"
    HEROGPU_LLM: Final[str] = "HEROGPU_LLM"
    KIMI_LLM: Final[str] = "KIMI_LLM"
    MASTER_KEY: Final[str] = "MASTER_KEY"
    MESSAGING_SLACK: Final[str] = "MESSAGING_SLACK"
    MESSAGING_TEAMS: Final[str] = "MESSAGING_TEAMS"
    MESSAGING_TELEGRAM: Final[str] = "MESSAGING_TELEGRAM"
    MESSAGING_WHATSAPP: Final[str] = "MESSAGING_WHATSAPP"
    MINIMAX_LLM: Final[str] = "MINIMAX_LLM"
    MONGO_DATABASE: Final[str] = "MONGO_DATABASE"
    NVIDIA_LLM: Final[str] = "NVIDIA_LLM"
    OPENAI_LLM: Final[str] = "OPENAI_LLM"
    OPENROUTER_LLM: Final[str] = "OPENROUTER_LLM"
    PASSPHRASE_OTP: Final[str] = "PASSPHRASE_OTP"
    PAYMENT_RAZORPAY: Final[str] = "PAYMENT_RAZORPAY"
    PAYMENT_STRIPE: Final[str] = "PAYMENT_STRIPE"
    POSTGRES_DATABASE: Final[str] = "POSTGRES_DATABASE"
    REDIS: Final[str] = "REDIS"
    SENDGRID_EMAIL: Final[str] = "SENDGRID_EMAIL"
    SMS: Final[str] = "SMS"
    SMTP_EMAIL: Final[str] = "SMTP_EMAIL"
    SQS: Final[str] = "SQS"
    STORAGE_S3: Final[str] = "STORAGE_S3"
    URN: Final[str] = "URN"
    VALIDATION: Final[str] = "VALIDATION"
    VERCEL_GATEWAY_LLM: Final[str] = "VERCEL_GATEWAY_LLM"
    WEBHOOK: Final[str] = "WEBHOOK"
    XIAOMI_LLM: Final[str] = "XIAOMI_LLM"

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return type(self).__name__
