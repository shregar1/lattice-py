from typing import Final

from constants.abstraction import IConstant


# Who we call: each has a client in services/llm.
class LLMProvider(IConstant):
    ANTHROPIC: Final[str] = "anthropic"
    HEROGPU: Final[str] = "herogpu"
    OPENAI: Final[str] = "openai"
    OPENROUTER: Final[str] = "openrouter"
    VERCEL: Final[str] = "vercel"

    @property
    def entity(self) -> str:
        return "LLMProvider"


# Who made the model. OpenRouter and Vercel serve the models of many.
class ModelProvider(IConstant):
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
        return "ModelProvider"


# What a model does.
class ModelType(IConstant):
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
        return "ModelType"
