"""Select and construct utility implementations.

Import UtilityFactory from factories.utility. Resolve registered implementations through the corresponding dependency.

Class:
    UtilityFactory: Select and construct utility implementations.

Method:
    None.

Var:
    None.

Example:
    >>> from factories.utility import UtilityFactory
    >>> callable(UtilityFactory.registry)
    True
"""

from typing import Any, ClassVar

from abstractions.utility import UtilityLayer
from constants.layer.utility import Utility
from constants.llm import LLMProvider
from factories.abstraction import IFactory
from utilities.agent_tool import AgentToolUtility
from utilities.bytes import BytesUtility
from utilities.cache.local import LocalCacheUtility
from utilities.cache.redis import RedisUtility
from utilities.compression import BrotliUtility, GzipUtility, PayloadCompressionUtility, ZstdUtility
from utilities.crypto import CryptoUtility
from utilities.crypto.ecdh import ECDHUtility
from utilities.crypto.fernet import FernetCryptoUtility
from utilities.database.mongo import MongoDatabaseUtility
from utilities.database.postgres import PostgresDatabaseUtility
from utilities.document.claims import UploadClaims
from utilities.document.scanner import DocumentScanner
from utilities.email.sendgrid import SendGridEmailUtility
from utilities.email.smtp import SMTPEmailUtility
from utilities.env import EnvUtility, first_env
from utilities.export import ExportUtility
from utilities.faker import FakerUtility
from utilities.feature import FeatureUtility
from utilities.hmac import DeviceHMAC
from utilities.llm.abstraction import ILLMUtility
from utilities.llm.claude import ClaudeLLMUtility
from utilities.llm.deepseek import DeepSeekLLMUtility
from utilities.llm.fallback import FallbackLLMUtility
from utilities.llm.gemini import GeminiLLMUtility
from utilities.llm.glm import GLMLLMUtility
from utilities.llm.grok import GrokLLMUtility
from utilities.llm.herogpu import HeroGPULLMUtility
from utilities.llm.kimi import KimiLLMUtility
from utilities.llm.minimax import MiniMaxLLMUtility
from utilities.llm.nvidia import NvidiaLLMUtility
from utilities.llm.openai import AzureOpenAILLMUtility, OpenAILLMUtility
from utilities.llm.openrouter import OpenRouterLLMUtility
from utilities.llm.vercel import VercelGatewayLLMUtility
from utilities.llm.xiaomi import XiaomiLLMUtility
from utilities.messaging.slack import SlackMessagingUtility
from utilities.messaging.sms import SMSUtility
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
from utilities.performance.access_cache import AccessCacheUtility
from utilities.performance.resilience import ResilientReadUtility
from utilities.performance.runtime import RequestBudget
from utilities.queue.sqs import SQSUtility
from utilities.security.blacklist import BlacklistUtility
from utilities.security.hashing import HashingUtility
from utilities.security.hmac import HMACUtility
from utilities.security.jwt import JWTUtility
from utilities.security.key import KeyUtility
from utilities.security.master_key import MasterKeyUtility
from utilities.storage.s3 import S3StorageUtility
from utilities.urn import URNUtility
from utilities.validation import ValidationUtility
from utilities.webhook import WebhookUtility


class UtilityFactory(IFactory[UtilityLayer]):
    # Existing deployments use the utility names. Service clients use LLMProvider.
    """Select and construct utility implementations.

    Attributes:
        None.

    Methods:
        registry() (dict[str, type[Any]]): Map supported keys to utility implementations.
        get_llm(name, **kwargs) (ILLMUtility): Get llm.
        get_default_llm(primary=None, fallbacks=None) (ILLMUtility): Get default llm.

    Example:
        >>> from factories.utility import UtilityFactory
        >>> callable(UtilityFactory.registry)
        True
    """

    _aliases: ClassVar[dict[str, str]] = {
        LLMProvider.ANTHROPIC: ClaudeLLMUtility.provider,
        LLMProvider.VERCEL: VercelGatewayLLMUtility.provider,
    }

    def registry(self) -> dict[str, type[Any]]:
        """Map supported keys to utility implementations.

        Args:
            None.

        Returns:
            dict[str, type[Any]]: Implementation types indexed by provider key.

        Raises:
            None.
        """
        return {
            Utility.FEATURE: FeatureUtility,
            Utility.DEVICE_HMAC: DeviceHMAC,
            Utility.UPLOAD_CLAIMS: UploadClaims,
            Utility.DOCUMENT_SCANNER: DocumentScanner,
            Utility.KEY: KeyUtility,
            Utility.AGENT_TOOL: AgentToolUtility,
            Utility.ALPHABETIC_OTP: AlphabeticOTPUtility,
            Utility.ALPHANUMERIC_OTP: AlphanumericOTPUtility,
            Utility.AZURE_OPENAI_LLM: AzureOpenAILLMUtility,
            Utility.BLACKLIST: BlacklistUtility,
            Utility.BROTLI: BrotliUtility,
            Utility.BYTES: BytesUtility,
            Utility.GZIP: GzipUtility,
            Utility.PAYLOAD_COMPRESSION: PayloadCompressionUtility,
            Utility.ZSTD: ZstdUtility,
            Utility.CLAUDE_LLM: ClaudeLLMUtility,
            Utility.CRYPTO: CryptoUtility,
            Utility.DEEPSEEK_LLM: DeepSeekLLMUtility,
            Utility.DIGIT_OTP: DigitOTPUtility,
            Utility.ECDH: ECDHUtility,
            Utility.ENV: EnvUtility,
            Utility.RESILIENT_READ: ResilientReadUtility,
            Utility.REQUEST_BUDGET: RequestBudget,
            Utility.ACCESS_CACHE: AccessCacheUtility,
            Utility.EXPORT: ExportUtility,
            Utility.LOCAL_CACHE: LocalCacheUtility,
            Utility.FAKER: FakerUtility,
            Utility.FALLBACK_LLM: FallbackLLMUtility,
            Utility.FERNET_CRYPTO: FernetCryptoUtility,
            Utility.GEMINI_LLM: GeminiLLMUtility,
            Utility.GLM_LLM: GLMLLMUtility,
            Utility.GROK_LLM: GrokLLMUtility,
            Utility.HASHING: HashingUtility,
            Utility.HEX_OTP: HexOTPUtility,
            Utility.HMAC: HMACUtility,
            Utility.JWT: JWTUtility,
            Utility.HEROGPU_LLM: HeroGPULLMUtility,
            Utility.KIMI_LLM: KimiLLMUtility,
            Utility.MASTER_KEY: MasterKeyUtility,
            Utility.MESSAGING_SLACK: SlackMessagingUtility,
            Utility.MESSAGING_TEAMS: TeamsMessagingUtility,
            Utility.MESSAGING_TELEGRAM: TelegramMessagingUtility,
            Utility.MESSAGING_WHATSAPP: WhatsAppMessagingUtility,
            Utility.MINIMAX_LLM: MiniMaxLLMUtility,
            Utility.MONGO_DATABASE: MongoDatabaseUtility,
            Utility.NVIDIA_LLM: NvidiaLLMUtility,
            Utility.OPENAI_LLM: OpenAILLMUtility,
            Utility.OPENROUTER_LLM: OpenRouterLLMUtility,
            Utility.PASSPHRASE_OTP: PassphraseOTPUtility,
            Utility.PAYMENT_RAZORPAY: RazorpayGatewayUtility,
            Utility.PAYMENT_STRIPE: StripeGatewayUtility,
            Utility.POSTGRES_DATABASE: PostgresDatabaseUtility,
            Utility.REDIS: RedisUtility,
            Utility.SENDGRID_EMAIL: SendGridEmailUtility,
            Utility.SMS: SMSUtility,
            Utility.SMTP_EMAIL: SMTPEmailUtility,
            Utility.SQS: SQSUtility,
            Utility.STORAGE_S3: S3StorageUtility,
            Utility.URN: URNUtility,
            Utility.VALIDATION: ValidationUtility,
            Utility.VERCEL_GATEWAY_LLM: VercelGatewayLLMUtility,
            Utility.WEBHOOK: WebhookUtility,
            Utility.XIAOMI_LLM: XiaomiLLMUtility,
        }

    def get_llm(self, name: str, **kwargs: Any) -> ILLMUtility:
        # A name is "provider" or "provider:model".
        """Get llm.

        Args:
            name (str): Name that identifies the requested item.
            kwargs (Any): Additional keyword arguments.

        Returns:
            ILLMUtility: Llm returned to the caller.

        Raises:
            ValueError: There is no LLM provider 'provider'.
        """
        provider, _, model = name.partition(":")
        if model.strip():
            kwargs["model"] = model.strip()
        normalized = provider.strip().lower()
        target = self._aliases.get(normalized, normalized)
        for key, option in self.registry().items():
            if (
                issubclass(option, ILLMUtility)
                and option is not FallbackLLMUtility
                and option.provider == target
            ):
                return self.get_instance(key, **kwargs)
        raise ValueError(f"There is no LLM provider '{provider}'")

    def get_default_llm(self, primary: str | None = None, fallbacks: str | None = None) -> ILLMUtility:
        """Get default llm.

        Args:
            primary (str | None): Primary.
            fallbacks (str | None): Fallbacks.

        Returns:
            ILLMUtility: Default llm returned to the caller.

        Raises:
            None.
        """
        primary = primary or first_env("LLM_PROVIDER", default="claude")
        fallbacks = fallbacks if fallbacks is not None else first_env("LLM_FALLBACKS", default="")
        names = [primary, *(name.strip() for name in fallbacks.split(",") if name.strip())]
        providers = [self.get_llm(name) for name in names]
        return providers[0] if len(providers) == 1 else FallbackLLMUtility(providers)
