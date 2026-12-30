"""Define llm constants types.

Import LLMProvider, ModelProvider, ModelType from constants.llm.

Class:
    LLMProvider: Define the supported values for LLM provider.
    ModelProvider: Define the supported values for model provider.
    ModelType: Define the supported values for model type.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.llm import LLMProvider
    >>> hasattr(LLMProvider, "ANTHROPIC")
    True
"""

from typing import Final

from constants.abstraction import IConstant


# Who we call: each has a client in services/llm.
class LLMProvider(IConstant):
    """Define the supported values for LLM provider.

    Attributes:
        ANTHROPIC (Final[str]): Named value for anthropic.
        HEROGPU (Final[str]): Named value for herogpu.
        OPENAI (Final[str]): Named value for openai.
        OPENROUTER (Final[str]): Named value for openrouter.
        VERCEL (Final[str]): Named value for vercel.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.llm import LLMProvider
        >>> hasattr(LLMProvider, "ANTHROPIC")
        True
    """

    ANTHROPIC: Final[str] = "anthropic"
    HEROGPU: Final[str] = "herogpu"
    OPENAI: Final[str] = "openai"
    OPENROUTER: Final[str] = "openrouter"
    VERCEL: Final[str] = "vercel"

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
        return "LLMProvider"


# Who made the model. OpenRouter and Vercel serve the models of many.
class ModelProvider(IConstant):
    """Define the supported values for model provider.

    Attributes:
        ANTHROPIC (Final[str]): Named value for anthropic.
        ASSEMBLYAI (Final[str]): Named value for assemblyai.
        BLACK_FOREST_LABS (Final[str]): Named value for black forest labs.
        BYTEDANCE (Final[str]): Named value for bytedance.
        COHERE (Final[str]): Named value for cohere.
        DEEPSEEK (Final[str]): Named value for deepseek.
        ELEVENLABS (Final[str]): Named value for elevenlabs.
        GOOGLE (Final[str]): Named value for google.
        HEROGPU (Final[str]): Named value for herogpu.
        KLING (Final[str]): Named value for kling.
        META (Final[str]): Named value for meta.
        MICROSOFT (Final[str]): Named value for microsoft.
        MISTRAL (Final[str]): Named value for mistral.
        MOONSHOT (Final[str]): Named value for moonshot.
        OPENAI (Final[str]): Named value for openai.
        PERPLEXITY (Final[str]): Named value for perplexity.
        QWEN (Final[str]): Named value for qwen.
        RECRAFT (Final[str]): Named value for recraft.
        RUNWAY (Final[str]): Named value for runway.
        SCALEDOWN (Final[str]): Named value for scaledown.
        VOYAGE (Final[str]): Named value for voyage.
        XAI (Final[str]): Named value for xai.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.llm import ModelProvider
        >>> hasattr(ModelProvider, "ANTHROPIC")
        True
    """

    ANTHROPIC: Final[str] = "anthropic"
    ASSEMBLYAI: Final[str] = "assemblyai"
    BLACK_FOREST_LABS: Final[str] = "black-forest-labs"
    BYTEDANCE: Final[str] = "bytedance"
    COHERE: Final[str] = "cohere"
    DEEPSEEK: Final[str] = "deepseek"
    ELEVENLABS: Final[str] = "elevenlabs"
    GOOGLE: Final[str] = "google"
    HEROGPU: Final[str] = "herogpu"
    KLING: Final[str] = "kling"
    META: Final[str] = "meta"
    MICROSOFT: Final[str] = "microsoft"
    MISTRAL: Final[str] = "mistral"
    MOONSHOT: Final[str] = "moonshot"
    OPENAI: Final[str] = "openai"
    PERPLEXITY: Final[str] = "perplexity"
    QWEN: Final[str] = "qwen"
    RECRAFT: Final[str] = "recraft"
    RUNWAY: Final[str] = "runway"
    SCALEDOWN: Final[str] = "scaledown"
    VOYAGE: Final[str] = "voyage"
    XAI: Final[str] = "xai"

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
        return "ModelProvider"


# What a model does.
class ModelType(IConstant):
    """Define the supported values for model type.

    Attributes:
        TEXT (Final[str]): Named value for text.
        CLASSIFICATION (Final[str]): Named value for classification.
        DECISION (Final[str]): Named value for decision.
        EMBEDDING (Final[str]): Named value for embedding.
        RERANKING (Final[str]): Named value for reranking.
        EXTRACTION (Final[str]): Named value for extraction.
        MODERATION (Final[str]): Named value for moderation.
        TTS (Final[str]): Named value for tts.
        STT (Final[str]): Named value for stt.
        SPEECH_TO_SPEECH (Final[str]): Named value for speech to speech.
        TEXT_TO_MUSIC (Final[str]): Named value for text to music.
        TEXT_TO_IMAGE (Final[str]): Named value for text to image.
        IMAGE_TO_IMAGE (Final[str]): Named value for image to image.
        TEXT_TO_VIDEO (Final[str]): Named value for text to video.
        IMAGE_TO_VIDEO (Final[str]): Named value for image to video.
        VIDEO_TO_VIDEO (Final[str]): Named value for video to video.
        CDM (Final[str]): Named value for cdm.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.llm import ModelType
        >>> hasattr(ModelType, "TEXT")
        True
    """

    TEXT: Final[str] = "text"
    CLASSIFICATION: Final[str] = "classification"
    DECISION: Final[str] = "decision"
    EMBEDDING: Final[str] = "embedding"
    RERANKING: Final[str] = "reranking"
    EXTRACTION: Final[str] = "extraction"
    MODERATION: Final[str] = "moderation"
    TTS: Final[str] = "tts"
    STT: Final[str] = "stt"
    SPEECH_TO_SPEECH: Final[str] = "speech-to-speech"
    TEXT_TO_MUSIC: Final[str] = "text-to-music"
    TEXT_TO_IMAGE: Final[str] = "text-to-image"
    IMAGE_TO_IMAGE: Final[str] = "image-to-image"
    TEXT_TO_VIDEO: Final[str] = "text-to-video"
    IMAGE_TO_VIDEO: Final[str] = "image-to-video"
    VIDEO_TO_VIDEO: Final[str] = "video-to-video"
    CDM: Final[str] = "cdm"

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
        return "ModelType"
