from typing import Any

from factories.abstraction import IFactory
from utilities.abstraction import IUtility
from utilities.crypto import CryptoUtility
from utilities.database.mongo import MongoDatabaseUtility
from utilities.database.postgres import PostgresDatabaseUtility
from utilities.ecdh import ECDHUtility
from utilities.email.sendgrid import SendGridEmailUtility
from utilities.email.smtp import SMTPEmailUtility
from utilities.env import EnvUtility
from utilities.fernet import FernetCryptoUtility
from utilities.hashing import HashingUtility
from utilities.hmac import HMACUtility
from utilities.jwt import JWTUtility
from utilities.llm.claude import ClaudeLLMUtility
from utilities.llm.fallback import FallbackLLMUtility
from utilities.llm.gemini import GeminiLLMUtility
from utilities.llm.openai import AzureOpenAILLMUtility, OpenAILLMUtility
from utilities.llm.openai_compatible import (
    DeepSeekLLMUtility,
    GLMLLMUtility,
    GrokLLMUtility,
    KimiLLMUtility,
    MiniMaxLLMUtility,
    NemotronLLMUtility,
    OpenRouterLLMUtility,
    VercelGatewayLLMUtility,
    XiaomiLLMUtility,
)
from utilities.master_key import MasterKeyUtility
from utilities.messaging.slack import SlackMessagingUtility
from utilities.messaging.teams import TeamsMessagingUtility
from utilities.messaging.telegram import TelegramMessagingUtility
from utilities.messaging.whatsapp import WhatsAppMessagingUtility
from utilities.otp.alphabetic import AlphabeticOTPUtility
from utilities.otp.alphanumeric import AlphanumericOTPUtility
from utilities.otp.digit import DigitOTPUtility
from utilities.otp.hex import HexOTPUtility
from utilities.otp.passphrase import PassphraseOTPUtility
from utilities.payments.razorpay import RazorpayGatewayUtility
from utilities.payments.stripe import StripeGatewayUtility
from utilities.queue.sqs import SQSUtility
from utilities.redis import RedisUtility
from utilities.sms import SMSUtility
from utilities.storage.s3 import S3StorageUtility
from utilities.urn import URNUtility
from utilities.validation import ValidationUtility
from utilities.webhook import WebhookUtility


class UtilityFactory(IFactory[IUtility]):
    def registry(self) -> dict[str, type[Any]]:
        return {
            "AlphabeticOTPUtility": AlphabeticOTPUtility,
            "AlphanumericOTPUtility": AlphanumericOTPUtility,
            "AzureOpenAILLMUtility": AzureOpenAILLMUtility,
            "ClaudeLLMUtility": ClaudeLLMUtility,
            "CryptoUtility": CryptoUtility,
            "DeepSeekLLMUtility": DeepSeekLLMUtility,
            "DigitOTPUtility": DigitOTPUtility,
            "ECDHUtility": ECDHUtility,
            "EnvUtility": EnvUtility,
            "FallbackLLMUtility": FallbackLLMUtility,
            "FernetCryptoUtility": FernetCryptoUtility,
            "GLMLLMUtility": GLMLLMUtility,
            "GeminiLLMUtility": GeminiLLMUtility,
            "GrokLLMUtility": GrokLLMUtility,
            "HMACUtility": HMACUtility,
            "HashingUtility": HashingUtility,
            "HexOTPUtility": HexOTPUtility,
            "JWTUtility": JWTUtility,
            "KimiLLMUtility": KimiLLMUtility,
            "MasterKeyUtility": MasterKeyUtility,
            "MiniMaxLLMUtility": MiniMaxLLMUtility,
            "MongoDatabaseUtility": MongoDatabaseUtility,
            "NemotronLLMUtility": NemotronLLMUtility,
            "OpenAILLMUtility": OpenAILLMUtility,
            "OpenRouterLLMUtility": OpenRouterLLMUtility,
            "PassphraseOTPUtility": PassphraseOTPUtility,
            "PostgresDatabaseUtility": PostgresDatabaseUtility,
            "RazorpayGatewayUtility": RazorpayGatewayUtility,
            "RedisUtility": RedisUtility,
            "S3StorageUtility": S3StorageUtility,
            "SMSUtility": SMSUtility,
            "SMTPEmailUtility": SMTPEmailUtility,
            "SQSUtility": SQSUtility,
            "SendGridEmailUtility": SendGridEmailUtility,
            "SlackMessagingUtility": SlackMessagingUtility,
            "StripeGatewayUtility": StripeGatewayUtility,
            "TeamsMessagingUtility": TeamsMessagingUtility,
            "TelegramMessagingUtility": TelegramMessagingUtility,
            "URNUtility": URNUtility,
            "ValidationUtility": ValidationUtility,
            "VercelGatewayLLMUtility": VercelGatewayLLMUtility,
            "WebhookUtility": WebhookUtility,
            "WhatsAppMessagingUtility": WhatsAppMessagingUtility,
            "XiaomiLLMUtility": XiaomiLLMUtility,
        }
