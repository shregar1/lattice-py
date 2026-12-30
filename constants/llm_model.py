"""Define the supported values for LLM models.

Import LLMModels from constants.llm_model.

Class:
    LLMModels: Define the supported values for LLM models.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.llm_model import LLMModels
    >>> hasattr(LLMModels, "ANTHROPIC_CLAUDE_FABLE_5_2")
    True
"""

from typing import Final

from constants.abstraction import IConstant
from constants.llm import LLMProvider, ModelProvider, ModelType
from dependencies.dto import dto_type
from dtos.service.llm.model import ModelDTO


# Named by client, then model: the same model has another code at each client.
_model = dto_type(ModelDTO)


class LLMModels(IConstant):
    # anthropic
    """Define the supported values for LLM models.

    Attributes:
        ANTHROPIC_CLAUDE_FABLE_5_2 (Final[ModelDTO]): Named value for anthropic claude fable 5 2.
        ANTHROPIC_CLAUDE_OPUS_5_5 (Final[ModelDTO]): Named value for anthropic claude opus 5 5.
        ANTHROPIC_CLAUDE_SONNET_5_5 (Final[ModelDTO]): Named value for anthropic claude sonnet 5 5.
        ANTHROPIC_CLAUDE_HAIKU_5_5 (Final[ModelDTO]): Named value for anthropic claude haiku 5 5.
        OPENAI_GPT_6_3_ASTRA (Final[ModelDTO]): Named value for openai gpt 6 3 astra.
        OPENAI_GPT_6_2_SOL (Final[ModelDTO]): Named value for openai gpt 6 2 sol.
        OPENAI_GPT_6_1_TERRA (Final[ModelDTO]): Named value for openai gpt 6 1 terra.
        OPENAI_GPT_6_LUNA (Final[ModelDTO]): Named value for openai gpt 6 luna.
        OPENAI_GPT_4O_MINI (Final[ModelDTO]): Named value for openai gpt 4 o mini.
        OPENAI_TEXT_EMBEDDING_3_LARGE (Final[ModelDTO]): Named value for openai text embedding 3 large.
        OPENAI_TEXT_EMBEDDING_3_SMALL (Final[ModelDTO]): Named value for openai text embedding 3 small.
        OPENAI_OMNI_MODERATION_LATEST (Final[ModelDTO]): Named value for openai omni moderation latest.
        OPENAI_GPT_4O_MINI_TTS (Final[ModelDTO]): Named value for openai gpt 4 o mini tts.
        OPENAI_TTS_1 (Final[ModelDTO]): Named value for openai tts 1.
        OPENAI_TTS_1_HD (Final[ModelDTO]): Named value for openai tts 1 hd.
        OPENAI_GPT_TRANSCRIBE (Final[ModelDTO]): Named value for openai gpt transcribe.
        OPENAI_GPT_4O_TRANSCRIBE (Final[ModelDTO]): Named value for openai gpt 4 o transcribe.
        OPENAI_WHISPER_1 (Final[ModelDTO]): Named value for openai whisper 1.
        OPENAI_GPT_LIVE_1_2 (Final[ModelDTO]): Named value for openai gpt live 1 2.
        OPENAI_GPT_REALTIME_2_1 (Final[ModelDTO]): Named value for openai gpt realtime 2 1.
        OPENAI_GPT_IMAGE_2_6_SUNBURST (Final[ModelDTO]): Named value for openai gpt image 2 6 sunburst.
        OPENAI_GPT_IMAGE_2_6_FLARE (Final[ModelDTO]): Named value for openai gpt image 2 6 flare.
        HEROGPU_ZLM_V1_IAB_CLASSIFY_EDGE (Final[ModelDTO]): Named value for herogpu zlm v1 iab classify edge.
        OPENROUTER_CLAUDE_FABLE_5_2 (Final[ModelDTO]): Named value for openrouter claude fable 5 2.
        OPENROUTER_CLAUDE_OPUS_5_5 (Final[ModelDTO]): Named value for openrouter claude opus 5 5.
        OPENROUTER_CLAUDE_SONNET_5_5 (Final[ModelDTO]): Named value for openrouter claude sonnet 5 5.
        OPENROUTER_CLAUDE_HAIKU_5_5 (Final[ModelDTO]): Named value for openrouter claude haiku 5 5.
        OPENROUTER_GPT_6_3_ASTRA (Final[ModelDTO]): Named value for openrouter gpt 6 3 astra.
        OPENROUTER_GPT_6_2_SOL (Final[ModelDTO]): Named value for openrouter gpt 6 2 sol.
        OPENROUTER_GPT_6_LUNA (Final[ModelDTO]): Named value for openrouter gpt 6 luna.
        OPENROUTER_GEMINI_4_NEON (Final[ModelDTO]): Named value for openrouter gemini 4 neon.
        OPENROUTER_GEMINI_3_8_FLASH (Final[ModelDTO]): Named value for openrouter gemini 3 8 flash.
        OPENROUTER_GROK_4_7 (Final[ModelDTO]): Named value for openrouter grok 4 7.
        OPENROUTER_DEEPSEEK_V4_1_FLASH (Final[ModelDTO]): Named value for openrouter deepseek v4 1 flash.
        OPENROUTER_MISTRAL_LARGE_4_0 (Final[ModelDTO]): Named value for openrouter mistral large 4 0.
        OPENROUTER_MUSE_SPARK_1_3 (Final[ModelDTO]): Named value for openrouter muse spark 1 3.
        OPENROUTER_KIMI_K3_1_PRO (Final[ModelDTO]): Named value for openrouter kimi k3 1 pro.
        OPENROUTER_QWEN4_MAX (Final[ModelDTO]): Named value for openrouter qwen4 max.
        OPENROUTER_QWEN3_7_FLASH (Final[ModelDTO]): Named value for openrouter qwen3 7 flash.
        OPENROUTER_GEMINI_DECISION_2 (Final[ModelDTO]): Named value for openrouter gemini decision 2.
        OPENROUTER_MICROSOFT_DECISION_1_1 (Final[ModelDTO]): Named value for openrouter microsoft decision 1 1.
        OPENROUTER_PPLX_DECIDER_V1_2 (Final[ModelDTO]): Named value for openrouter pplx decider v1 2.
        OPENROUTER_GEMINI_EMBEDDING_2 (Final[ModelDTO]): Named value for openrouter gemini embedding 2.
        OPENROUTER_EMBED_5_PRO (Final[ModelDTO]): Named value for openrouter embed 5 pro.
        OPENROUTER_EMBED_5_FAST (Final[ModelDTO]): Named value for openrouter embed 5 fast.
        OPENROUTER_RERANK_5_PRO (Final[ModelDTO]): Named value for openrouter rerank 5 pro.
        OPENROUTER_RERANK_5_FAST (Final[ModelDTO]): Named value for openrouter rerank 5 fast.
        OPENROUTER_QWEN3_RERANKER_8B (Final[ModelDTO]): Named value for openrouter qwen3 reranker 8 b.
        OPENROUTER_EXTRACT (Final[ModelDTO]): Named value for openrouter extract.
        OPENROUTER_ELEVEN_V4 (Final[ModelDTO]): Named value for openrouter eleven v4.
        OPENROUTER_ELEVEN_V4_TURBO (Final[ModelDTO]): Named value for openrouter eleven v4 turbo.
        OPENROUTER_ASSEMBLYAI_TTS_1_1 (Final[ModelDTO]): Named value for openrouter assemblyai tts 1 1.
        OPENROUTER_SCRIBE_V2 (Final[ModelDTO]): Named value for openrouter scribe v2.
        OPENROUTER_UNIVERSAL_3_6_PRO (Final[ModelDTO]): Named value for openrouter universal 3 6 pro.
        OPENROUTER_GEMINI_3_5_TRANSCRIBE (Final[ModelDTO]): Named value for openrouter gemini 3 5 transcribe.
        OPENROUTER_LYRIA_4 (Final[ModelDTO]): Named value for openrouter lyria 4.
        OPENROUTER_GPT_IMAGE_2_6_SUNBURST (Final[ModelDTO]): Named value for openrouter gpt image 2 6 sunburst.
        OPENROUTER_GEMINI_NANO_BANANA_3 (Final[ModelDTO]): Named value for openrouter gemini nano banana 3.
        OPENROUTER_FLUX_3_1_IMAGE (Final[ModelDTO]): Named value for openrouter flux 3 1 image.
        OPENROUTER_RECRAFT_V4_1_FLASH (Final[ModelDTO]): Named value for openrouter recraft v4 1 flash.
        OPENROUTER_REMOVE_BACKGROUND (Final[ModelDTO]): Named value for openrouter remove background.
        OPENROUTER_VEO_3_1 (Final[ModelDTO]): Named value for openrouter veo 3 1.
        OPENROUTER_SEEDANCE_2_6 (Final[ModelDTO]): Named value for openrouter seedance 2 6.
        OPENROUTER_FLUX_3_1_VIDEO (Final[ModelDTO]): Named value for openrouter flux 3 1 video.
        OPENROUTER_GEN_4_5 (Final[ModelDTO]): Named value for openrouter gen 4 5.
        OPENROUTER_ALEPH_2 (Final[ModelDTO]): Named value for openrouter aleph 2.
        VERCEL_CLAUDE_FABLE_5_2 (Final[ModelDTO]): Named value for vercel claude fable 5 2.
        VERCEL_CLAUDE_OPUS_5_5 (Final[ModelDTO]): Named value for vercel claude opus 5 5.
        VERCEL_CLAUDE_SONNET_5_5 (Final[ModelDTO]): Named value for vercel claude sonnet 5 5.
        VERCEL_CLAUDE_HAIKU_5_5 (Final[ModelDTO]): Named value for vercel claude haiku 5 5.
        VERCEL_GPT_6_2_ASTRA (Final[ModelDTO]): Named value for vercel gpt 6 2 astra.
        VERCEL_GPT_6_1_SOL (Final[ModelDTO]): Named value for vercel gpt 6 1 sol.
        VERCEL_GPT_6_LUNA (Final[ModelDTO]): Named value for vercel gpt 6 luna.
        VERCEL_GPT_4O_MINI (Final[ModelDTO]): Named value for vercel gpt 4 o mini.
        VERCEL_GEMINI_4_NEON (Final[ModelDTO]): Named value for vercel gemini 4 neon.
        VERCEL_GEMINI_3_8_FLASH (Final[ModelDTO]): Named value for vercel gemini 3 8 flash.
        VERCEL_DEEPSEEK_V4_1_FLASH (Final[ModelDTO]): Named value for vercel deepseek v4 1 flash.
        VERCEL_MISTRAL_LARGE_4 (Final[ModelDTO]): Named value for vercel mistral large 4.
        VERCEL_MUSE_SPARK_1_3 (Final[ModelDTO]): Named value for vercel muse spark 1 3.
        VERCEL_KIMI_K3_1_PRO (Final[ModelDTO]): Named value for vercel kimi k3 1 pro.
        VERCEL_QWEN4_MAX (Final[ModelDTO]): Named value for vercel qwen4 max.
        VERCEL_GEMINI_DECISION_2 (Final[ModelDTO]): Named value for vercel gemini decision 2.
        VERCEL_DECISION_1_1 (Final[ModelDTO]): Named value for vercel decision 1 1.
        VERCEL_GPT_6_LUNA_DECISIONS (Final[ModelDTO]): Named value for vercel gpt 6 luna decisions.
        VERCEL_PPLX_DECIDER_V1_3 (Final[ModelDTO]): Named value for vercel pplx decider v1 3.
        VERCEL_PPLX_DECIDER_FLASH_V1_3 (Final[ModelDTO]): Named value for vercel pplx decider flash v1 3.
        VERCEL_TEXT_EMBEDDING_3_LARGE (Final[ModelDTO]): Named value for vercel text embedding 3 large.
        VERCEL_TEXT_EMBEDDING_3_SMALL (Final[ModelDTO]): Named value for vercel text embedding 3 small.
        VERCEL_GEMINI_EMBEDDING_2 (Final[ModelDTO]): Named value for vercel gemini embedding 2.
        VERCEL_EMBED_V5_0_PRO (Final[ModelDTO]): Named value for vercel embed v5 0 pro.
        VERCEL_VOYAGE_4_LARGE (Final[ModelDTO]): Named value for vercel voyage 4 large.
        VERCEL_RERANK_V5_PRO (Final[ModelDTO]): Named value for vercel rerank v5 pro.
        VERCEL_RERANK_V5_FAST (Final[ModelDTO]): Named value for vercel rerank v5 fast.
        VERCEL_RERANK_3 (Final[ModelDTO]): Named value for vercel rerank 3.
        VERCEL_RERANK_3_LITE (Final[ModelDTO]): Named value for vercel rerank 3 lite.
        VERCEL_EXTRACT_1 (Final[ModelDTO]): Named value for vercel extract 1.
        VERCEL_ELEVEN_V4 (Final[ModelDTO]): Named value for vercel eleven v4.
        VERCEL_ELEVEN_V4_TURBO (Final[ModelDTO]): Named value for vercel eleven v4 turbo.
        VERCEL_GEMINI_3_8_FLASH_TTS (Final[ModelDTO]): Named value for vercel gemini 3 8 flash tts.
        VERCEL_TTS_1 (Final[ModelDTO]): Named value for vercel tts 1.
        VERCEL_SCRIBE_V2 (Final[ModelDTO]): Named value for vercel scribe v2.
        VERCEL_STT_3_7 (Final[ModelDTO]): Named value for vercel stt 3 7.
        VERCEL_GEMINI_3_5_TRANSCRIBE (Final[ModelDTO]): Named value for vercel gemini 3 5 transcribe.
        VERCEL_GPT_TRANSCRIBE (Final[ModelDTO]): Named value for vercel gpt transcribe.
        VERCEL_GPT_LIVE_1_1 (Final[ModelDTO]): Named value for vercel gpt live 1 1.
        VERCEL_GEMINI_3_8_LIVE (Final[ModelDTO]): Named value for vercel gemini 3 8 live.
        VERCEL_MUSIC_V2_5 (Final[ModelDTO]): Named value for vercel music v2 5.
        VERCEL_GPT_IMAGE_2_6_SUNBURST (Final[ModelDTO]): Named value for vercel gpt image 2 6 sunburst.
        VERCEL_FLUX_3_1_IMAGE (Final[ModelDTO]): Named value for vercel flux 3 1 image.
        VERCEL_RECRAFT_V4_1_FLASH (Final[ModelDTO]): Named value for vercel recraft v4 1 flash.
        VERCEL_VEO_3_1_GENERATE_001 (Final[ModelDTO]): Named value for vercel veo 3 1 generate 001.
        VERCEL_SEEDANCE_2_6 (Final[ModelDTO]): Named value for vercel seedance 2 6.
        VERCEL_FLUX_3_1_VIDEO (Final[ModelDTO]): Named value for vercel flux 3 1 video.
        VERCEL_KLING_V3_0_T2V (Final[ModelDTO]): Named value for vercel kling v3 0 t2 v.
        VERCEL_KLING_V3_0_I2V (Final[ModelDTO]): Named value for vercel kling v3 0 i2 v.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.llm_model import LLMModels
        >>> hasattr(LLMModels, "ANTHROPIC_CLAUDE_FABLE_5_2")
        True
    """

    ANTHROPIC_CLAUDE_FABLE_5_2: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ANTHROPIC,
        code="claude-fable-5-2",
        client_provider=LLMProvider.ANTHROPIC,
        model_type=ModelType.TEXT,
    )
    ANTHROPIC_CLAUDE_OPUS_5_5: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ANTHROPIC,
        code="claude-opus-5-5",
        client_provider=LLMProvider.ANTHROPIC,
        model_type=ModelType.TEXT,
    )
    ANTHROPIC_CLAUDE_SONNET_5_5: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ANTHROPIC,
        code="claude-sonnet-5-5",
        client_provider=LLMProvider.ANTHROPIC,
        model_type=ModelType.TEXT,
    )
    ANTHROPIC_CLAUDE_HAIKU_5_5: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ANTHROPIC,
        code="claude-haiku-5-5",
        client_provider=LLMProvider.ANTHROPIC,
        model_type=ModelType.TEXT,
    )
    # openai
    OPENAI_GPT_6_3_ASTRA: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="gpt-6.3-astra",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TEXT,
    )
    OPENAI_GPT_6_2_SOL: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="gpt-6.2-sol",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TEXT,
    )
    OPENAI_GPT_6_1_TERRA: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="gpt-6.1-terra",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TEXT,
    )
    OPENAI_GPT_6_LUNA: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="gpt-6-luna",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TEXT,
    )
    OPENAI_GPT_4O_MINI: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="gpt-4o-mini",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TEXT,
    )
    OPENAI_TEXT_EMBEDDING_3_LARGE: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="text-embedding-3-large",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.EMBEDDING,
    )
    OPENAI_TEXT_EMBEDDING_3_SMALL: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="text-embedding-3-small",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.EMBEDDING,
    )
    OPENAI_OMNI_MODERATION_LATEST: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="omni-moderation-latest",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.MODERATION,
    )
    OPENAI_GPT_4O_MINI_TTS: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="gpt-4o-mini-tts",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TTS,
    )
    OPENAI_TTS_1: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="tts-1",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TTS,
    )
    OPENAI_TTS_1_HD: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="tts-1-hd",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TTS,
    )
    OPENAI_GPT_TRANSCRIBE: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="gpt-transcribe",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.STT,
    )
    OPENAI_GPT_4O_TRANSCRIBE: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="gpt-4o-transcribe",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.STT,
    )
    OPENAI_WHISPER_1: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="whisper-1",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.STT,
    )
    OPENAI_GPT_LIVE_1_2: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="gpt-live-1.2",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.SPEECH_TO_SPEECH,
    )
    OPENAI_GPT_REALTIME_2_1: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="gpt-realtime-2.1",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.SPEECH_TO_SPEECH,
    )
    OPENAI_GPT_IMAGE_2_6_SUNBURST: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="gpt-image-2.6-sunburst",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    OPENAI_GPT_IMAGE_2_6_FLARE: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="gpt-image-2.6-flare",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    # herogpu
    HEROGPU_ZLM_V1_IAB_CLASSIFY_EDGE: Final[ModelDTO] = _model(
        model_provider=ModelProvider.HEROGPU,
        code="zlm-v1-iab-classify-edge",
        client_provider=LLMProvider.HEROGPU,
        model_type=ModelType.CLASSIFICATION,
    )
    # openrouter
    OPENROUTER_CLAUDE_FABLE_5_2: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-fable-5.2",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_CLAUDE_OPUS_5_5: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-opus-5.5",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_CLAUDE_SONNET_5_5: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-sonnet-5.5",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_CLAUDE_HAIKU_5_5: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-haiku-5.5",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_GPT_6_3_ASTRA: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-6.3-astra",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_GPT_6_2_SOL: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-6.2-sol",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_GPT_6_LUNA: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-6-luna",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_GEMINI_4_NEON: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-4-neon",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_GEMINI_3_8_FLASH: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-3.8-flash",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_GROK_4_7: Final[ModelDTO] = _model(
        model_provider=ModelProvider.XAI,
        code="x-ai/grok-4.7",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_DEEPSEEK_V4_1_FLASH: Final[ModelDTO] = _model(
        model_provider=ModelProvider.DEEPSEEK,
        code="deepseek/deepseek-v4.1-flash",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_MISTRAL_LARGE_4_0: Final[ModelDTO] = _model(
        model_provider=ModelProvider.MISTRAL,
        code="mistralai/mistral-large-4-0",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_MUSE_SPARK_1_3: Final[ModelDTO] = _model(
        model_provider=ModelProvider.META,
        code="meta/muse-spark-1.3",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_KIMI_K3_1_PRO: Final[ModelDTO] = _model(
        model_provider=ModelProvider.MOONSHOT,
        code="moonshotai/kimi-k3.1-pro",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_QWEN4_MAX: Final[ModelDTO] = _model(
        model_provider=ModelProvider.QWEN,
        code="qwen/qwen4-max",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_QWEN3_7_FLASH: Final[ModelDTO] = _model(
        model_provider=ModelProvider.QWEN,
        code="qwen/qwen3.7-flash",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_GEMINI_DECISION_2: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-decision-2",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.DECISION,
    )
    OPENROUTER_MICROSOFT_DECISION_1_1: Final[ModelDTO] = _model(
        model_provider=ModelProvider.MICROSOFT,
        code="microsoft/microsoft-decision-1.1",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.DECISION,
    )
    OPENROUTER_PPLX_DECIDER_V1_2: Final[ModelDTO] = _model(
        model_provider=ModelProvider.PERPLEXITY,
        code="perplexity/pplx-decider-v1.2",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.DECISION,
    )
    OPENROUTER_GEMINI_EMBEDDING_2: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-embedding-2",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.EMBEDDING,
    )
    OPENROUTER_EMBED_5_PRO: Final[ModelDTO] = _model(
        model_provider=ModelProvider.COHERE,
        code="cohere/embed-5-pro",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.EMBEDDING,
    )
    OPENROUTER_EMBED_5_FAST: Final[ModelDTO] = _model(
        model_provider=ModelProvider.COHERE,
        code="cohere/embed-5-fast",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.EMBEDDING,
    )
    OPENROUTER_RERANK_5_PRO: Final[ModelDTO] = _model(
        model_provider=ModelProvider.COHERE,
        code="cohere/rerank-5-pro",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.RERANKING,
    )
    OPENROUTER_RERANK_5_FAST: Final[ModelDTO] = _model(
        model_provider=ModelProvider.COHERE,
        code="cohere/rerank-5-fast",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.RERANKING,
    )
    OPENROUTER_QWEN3_RERANKER_8B: Final[ModelDTO] = _model(
        model_provider=ModelProvider.QWEN,
        code="qwen/qwen3-reranker-8b",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.RERANKING,
    )
    OPENROUTER_EXTRACT: Final[ModelDTO] = _model(
        model_provider=ModelProvider.SCALEDOWN,
        code="scaledown/extract",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.EXTRACTION,
    )
    OPENROUTER_ELEVEN_V4: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ELEVENLABS,
        code="elevenlabs/eleven-v4",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TTS,
    )
    OPENROUTER_ELEVEN_V4_TURBO: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ELEVENLABS,
        code="elevenlabs/eleven-v4-turbo",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TTS,
    )
    OPENROUTER_ASSEMBLYAI_TTS_1_1: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ASSEMBLYAI,
        code="assemblyai/assemblyai-tts-1-1",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TTS,
    )
    OPENROUTER_SCRIBE_V2: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ELEVENLABS,
        code="elevenlabs/scribe-v2",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.STT,
    )
    OPENROUTER_UNIVERSAL_3_6_PRO: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ASSEMBLYAI,
        code="assemblyai/universal-3-6-pro",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.STT,
    )
    OPENROUTER_GEMINI_3_5_TRANSCRIBE: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-3.5-transcribe",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.STT,
    )
    OPENROUTER_LYRIA_4: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/lyria-4",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_MUSIC,
    )
    OPENROUTER_GPT_IMAGE_2_6_SUNBURST: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-image-2.6-sunburst",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    OPENROUTER_GEMINI_NANO_BANANA_3: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-nano-banana-3",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    OPENROUTER_FLUX_3_1_IMAGE: Final[ModelDTO] = _model(
        model_provider=ModelProvider.BLACK_FOREST_LABS,
        code="black-forest-labs/flux-3-1-image",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    OPENROUTER_RECRAFT_V4_1_FLASH: Final[ModelDTO] = _model(
        model_provider=ModelProvider.RECRAFT,
        code="recraft/recraft-v4.1-flash",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    OPENROUTER_REMOVE_BACKGROUND: Final[ModelDTO] = _model(
        model_provider=ModelProvider.RECRAFT,
        code="recraft/remove-background",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.IMAGE_TO_IMAGE,
    )
    OPENROUTER_VEO_3_1: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/veo-3.1",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    OPENROUTER_SEEDANCE_2_6: Final[ModelDTO] = _model(
        model_provider=ModelProvider.BYTEDANCE,
        code="bytedance/seedance-2.6",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    OPENROUTER_FLUX_3_1_VIDEO: Final[ModelDTO] = _model(
        model_provider=ModelProvider.BLACK_FOREST_LABS,
        code="black-forest-labs/flux-3-1-video",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    OPENROUTER_GEN_4_5: Final[ModelDTO] = _model(
        model_provider=ModelProvider.RUNWAY,
        code="runway/gen-4.5",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    OPENROUTER_ALEPH_2: Final[ModelDTO] = _model(
        model_provider=ModelProvider.RUNWAY,
        code="runway/aleph-2",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.VIDEO_TO_VIDEO,
    )
    # vercel
    VERCEL_CLAUDE_FABLE_5_2: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-fable-5.2",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_CLAUDE_OPUS_5_5: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-opus-5.5",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_CLAUDE_SONNET_5_5: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-sonnet-5.5",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_CLAUDE_HAIKU_5_5: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-haiku-5.5",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_GPT_6_2_ASTRA: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-6.2-astra",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_GPT_6_1_SOL: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-6.1-sol",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_GPT_6_LUNA: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-6-luna",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_GPT_4O_MINI: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-4o-mini",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_GEMINI_4_NEON: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-4-neon",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_GEMINI_3_8_FLASH: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-3.8-flash",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_DEEPSEEK_V4_1_FLASH: Final[ModelDTO] = _model(
        model_provider=ModelProvider.DEEPSEEK,
        code="deepseek/deepseek-v4.1-flash",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_MISTRAL_LARGE_4: Final[ModelDTO] = _model(
        model_provider=ModelProvider.MISTRAL,
        code="mistral/mistral-large-4",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_MUSE_SPARK_1_3: Final[ModelDTO] = _model(
        model_provider=ModelProvider.META,
        code="meta/muse-spark-1.3",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_KIMI_K3_1_PRO: Final[ModelDTO] = _model(
        model_provider=ModelProvider.MOONSHOT,
        code="moonshotai/kimi-k3.1-pro",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_QWEN4_MAX: Final[ModelDTO] = _model(
        model_provider=ModelProvider.QWEN,
        code="alibaba/qwen4-max",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_GEMINI_DECISION_2: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-decision-2",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.DECISION,
    )
    VERCEL_DECISION_1_1: Final[ModelDTO] = _model(
        model_provider=ModelProvider.MICROSOFT,
        code="microsoft/decision-1.1",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.DECISION,
    )
    VERCEL_GPT_6_LUNA_DECISIONS: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-6-luna-decisions",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.DECISION,
    )
    VERCEL_PPLX_DECIDER_V1_3: Final[ModelDTO] = _model(
        model_provider=ModelProvider.PERPLEXITY,
        code="perplexity/pplx-decider-v1.3",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.DECISION,
    )
    VERCEL_PPLX_DECIDER_FLASH_V1_3: Final[ModelDTO] = _model(
        model_provider=ModelProvider.PERPLEXITY,
        code="perplexity/pplx-decider-flash-v1.3",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.DECISION,
    )
    VERCEL_TEXT_EMBEDDING_3_LARGE: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="openai/text-embedding-3-large",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.EMBEDDING,
    )
    VERCEL_TEXT_EMBEDDING_3_SMALL: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="openai/text-embedding-3-small",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.EMBEDDING,
    )
    VERCEL_GEMINI_EMBEDDING_2: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-embedding-2",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.EMBEDDING,
    )
    VERCEL_EMBED_V5_0_PRO: Final[ModelDTO] = _model(
        model_provider=ModelProvider.COHERE,
        code="cohere/embed-v5.0-pro",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.EMBEDDING,
    )
    VERCEL_VOYAGE_4_LARGE: Final[ModelDTO] = _model(
        model_provider=ModelProvider.VOYAGE,
        code="voyage/voyage-4-large",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.EMBEDDING,
    )
    VERCEL_RERANK_V5_PRO: Final[ModelDTO] = _model(
        model_provider=ModelProvider.COHERE,
        code="cohere/rerank-v5-pro",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.RERANKING,
    )
    VERCEL_RERANK_V5_FAST: Final[ModelDTO] = _model(
        model_provider=ModelProvider.COHERE,
        code="cohere/rerank-v5-fast",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.RERANKING,
    )
    VERCEL_RERANK_3: Final[ModelDTO] = _model(
        model_provider=ModelProvider.VOYAGE,
        code="voyage/rerank-3",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.RERANKING,
    )
    VERCEL_RERANK_3_LITE: Final[ModelDTO] = _model(
        model_provider=ModelProvider.VOYAGE,
        code="voyage/rerank-3-lite",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.RERANKING,
    )
    VERCEL_EXTRACT_1: Final[ModelDTO] = _model(
        model_provider=ModelProvider.SCALEDOWN,
        code="scaledown/extract-1",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.EXTRACTION,
    )
    VERCEL_ELEVEN_V4: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ELEVENLABS,
        code="elevenlabs/eleven-v4",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TTS,
    )
    VERCEL_ELEVEN_V4_TURBO: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ELEVENLABS,
        code="elevenlabs/eleven-v4-turbo",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TTS,
    )
    VERCEL_GEMINI_3_8_FLASH_TTS: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-3.8-flash-tts",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TTS,
    )
    VERCEL_TTS_1: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="openai/tts-1",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TTS,
    )
    VERCEL_SCRIBE_V2: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ELEVENLABS,
        code="elevenlabs/scribe-v2",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.STT,
    )
    VERCEL_STT_3_7: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ASSEMBLYAI,
        code="assemblyai/stt-3.7",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.STT,
    )
    VERCEL_GEMINI_3_5_TRANSCRIBE: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-3.5-transcribe",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.STT,
    )
    VERCEL_GPT_TRANSCRIBE: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-transcribe",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.STT,
    )
    VERCEL_GPT_LIVE_1_1: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-live-1.1",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.SPEECH_TO_SPEECH,
    )
    VERCEL_GEMINI_3_8_LIVE: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-3.8-live",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.SPEECH_TO_SPEECH,
    )
    VERCEL_MUSIC_V2_5: Final[ModelDTO] = _model(
        model_provider=ModelProvider.ELEVENLABS,
        code="elevenlabs/music-v2.5",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_MUSIC,
    )
    VERCEL_GPT_IMAGE_2_6_SUNBURST: Final[ModelDTO] = _model(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-image-2.6-sunburst",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    VERCEL_FLUX_3_1_IMAGE: Final[ModelDTO] = _model(
        model_provider=ModelProvider.BLACK_FOREST_LABS,
        code="bfl/flux-3.1-image",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    VERCEL_RECRAFT_V4_1_FLASH: Final[ModelDTO] = _model(
        model_provider=ModelProvider.RECRAFT,
        code="recraft/recraft-v4.1-flash",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    VERCEL_VEO_3_1_GENERATE_001: Final[ModelDTO] = _model(
        model_provider=ModelProvider.GOOGLE,
        code="google/veo-3.1-generate-001",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    VERCEL_SEEDANCE_2_6: Final[ModelDTO] = _model(
        model_provider=ModelProvider.BYTEDANCE,
        code="bytedance/seedance-2.6",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    VERCEL_FLUX_3_1_VIDEO: Final[ModelDTO] = _model(
        model_provider=ModelProvider.BLACK_FOREST_LABS,
        code="bfl/flux-3.1-video",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    VERCEL_KLING_V3_0_T2V: Final[ModelDTO] = _model(
        model_provider=ModelProvider.KLING,
        code="klingai/kling-v3.0-t2v",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    VERCEL_KLING_V3_0_I2V: Final[ModelDTO] = _model(
        model_provider=ModelProvider.KLING,
        code="klingai/kling-v3.0-i2v",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.IMAGE_TO_VIDEO,
    )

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
        return "LLMModels"
