from typing import Final

from constants.abstraction import IConstant
from constants.llm import LLMProvider, ModelProvider, ModelType
from dtos.service.llm.model import ModelDTO


# Named by client, then model: the same model has another code at each client.
class LLMModels(IConstant):
    # anthropic
    ANTHROPIC_CLAUDE_FABLE_5_2: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ANTHROPIC,
        code="claude-fable-5-2",
        client_provider=LLMProvider.ANTHROPIC,
        model_type=ModelType.TEXT,
    )
    ANTHROPIC_CLAUDE_OPUS_5_5: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ANTHROPIC,
        code="claude-opus-5-5",
        client_provider=LLMProvider.ANTHROPIC,
        model_type=ModelType.TEXT,
    )
    ANTHROPIC_CLAUDE_SONNET_5_5: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ANTHROPIC,
        code="claude-sonnet-5-5",
        client_provider=LLMProvider.ANTHROPIC,
        model_type=ModelType.TEXT,
    )
    ANTHROPIC_CLAUDE_HAIKU_5_5: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ANTHROPIC,
        code="claude-haiku-5-5",
        client_provider=LLMProvider.ANTHROPIC,
        model_type=ModelType.TEXT,
    )
    # openai
    OPENAI_GPT_6_3_ASTRA: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="gpt-6.3-astra",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TEXT,
    )
    OPENAI_GPT_6_2_SOL: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="gpt-6.2-sol",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TEXT,
    )
    OPENAI_GPT_6_1_TERRA: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="gpt-6.1-terra",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TEXT,
    )
    OPENAI_GPT_6_LUNA: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="gpt-6-luna",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TEXT,
    )
    OPENAI_GPT_4O_MINI: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="gpt-4o-mini",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TEXT,
    )
    OPENAI_TEXT_EMBEDDING_3_LARGE: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="text-embedding-3-large",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.EMBEDDING,
    )
    OPENAI_TEXT_EMBEDDING_3_SMALL: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="text-embedding-3-small",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.EMBEDDING,
    )
    OPENAI_OMNI_MODERATION_LATEST: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="omni-moderation-latest",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.MODERATION,
    )
    OPENAI_GPT_4O_MINI_TTS: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="gpt-4o-mini-tts",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TTS,
    )
    OPENAI_TTS_1: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="tts-1",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TTS,
    )
    OPENAI_TTS_1_HD: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="tts-1-hd",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TTS,
    )
    OPENAI_GPT_TRANSCRIBE: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="gpt-transcribe",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.STT,
    )
    OPENAI_GPT_4O_TRANSCRIBE: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="gpt-4o-transcribe",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.STT,
    )
    OPENAI_WHISPER_1: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="whisper-1",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.STT,
    )
    OPENAI_GPT_LIVE_1_2: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="gpt-live-1.2",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.SPEECH_TO_SPEECH,
    )
    OPENAI_GPT_REALTIME_2_1: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="gpt-realtime-2.1",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.SPEECH_TO_SPEECH,
    )
    OPENAI_GPT_IMAGE_2_6_SUNBURST: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="gpt-image-2.6-sunburst",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    OPENAI_GPT_IMAGE_2_6_FLARE: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="gpt-image-2.6-flare",
        client_provider=LLMProvider.OPENAI,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    # herogpu
    HEROGPU_ZLM_V1_IAB_CLASSIFY_EDGE: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.HEROGPU,
        code="zlm-v1-iab-classify-edge",
        client_provider=LLMProvider.HEROGPU,
        model_type=ModelType.CLASSIFICATION,
    )
    # openrouter
    OPENROUTER_CLAUDE_FABLE_5_2: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-fable-5.2",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_CLAUDE_OPUS_5_5: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-opus-5.5",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_CLAUDE_SONNET_5_5: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-sonnet-5.5",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_CLAUDE_HAIKU_5_5: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-haiku-5.5",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_GPT_6_3_ASTRA: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-6.3-astra",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_GPT_6_2_SOL: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-6.2-sol",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_GPT_6_LUNA: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-6-luna",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_GEMINI_4_NEON: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-4-neon",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_GEMINI_3_8_FLASH: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-3.8-flash",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_GROK_4_7: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.XAI,
        code="x-ai/grok-4.7",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_DEEPSEEK_V4_1_FLASH: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.DEEPSEEK,
        code="deepseek/deepseek-v4.1-flash",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_MISTRAL_LARGE_4_0: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.MISTRAL,
        code="mistralai/mistral-large-4-0",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_MUSE_SPARK_1_3: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.META,
        code="meta/muse-spark-1.3",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_KIMI_K3_1_PRO: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.MOONSHOT,
        code="moonshotai/kimi-k3.1-pro",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_QWEN4_MAX: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.QWEN,
        code="qwen/qwen4-max",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_QWEN3_7_FLASH: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.QWEN,
        code="qwen/qwen3.7-flash",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT,
    )
    OPENROUTER_GEMINI_DECISION_2: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-decision-2",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.DECISION,
    )
    OPENROUTER_MICROSOFT_DECISION_1_1: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.MICROSOFT,
        code="microsoft/microsoft-decision-1.1",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.DECISION,
    )
    OPENROUTER_PPLX_DECIDER_V1_2: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.PERPLEXITY,
        code="perplexity/pplx-decider-v1.2",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.DECISION,
    )
    OPENROUTER_GEMINI_EMBEDDING_2: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-embedding-2",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.EMBEDDING,
    )
    OPENROUTER_EMBED_5_PRO: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.COHERE,
        code="cohere/embed-5-pro",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.EMBEDDING,
    )
    OPENROUTER_EMBED_5_FAST: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.COHERE,
        code="cohere/embed-5-fast",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.EMBEDDING,
    )
    OPENROUTER_RERANK_5_PRO: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.COHERE,
        code="cohere/rerank-5-pro",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.RERANKING,
    )
    OPENROUTER_RERANK_5_FAST: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.COHERE,
        code="cohere/rerank-5-fast",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.RERANKING,
    )
    OPENROUTER_QWEN3_RERANKER_8B: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.QWEN,
        code="qwen/qwen3-reranker-8b",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.RERANKING,
    )
    OPENROUTER_EXTRACT: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.SCALEDOWN,
        code="scaledown/extract",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.EXTRACTION,
    )
    OPENROUTER_ELEVEN_V4: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ELEVENLABS,
        code="elevenlabs/eleven-v4",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TTS,
    )
    OPENROUTER_ELEVEN_V4_TURBO: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ELEVENLABS,
        code="elevenlabs/eleven-v4-turbo",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TTS,
    )
    OPENROUTER_ASSEMBLYAI_TTS_1_1: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ASSEMBLYAI,
        code="assemblyai/assemblyai-tts-1-1",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TTS,
    )
    OPENROUTER_SCRIBE_V2: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ELEVENLABS,
        code="elevenlabs/scribe-v2",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.STT,
    )
    OPENROUTER_UNIVERSAL_3_6_PRO: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ASSEMBLYAI,
        code="assemblyai/universal-3-6-pro",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.STT,
    )
    OPENROUTER_GEMINI_3_5_TRANSCRIBE: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-3.5-transcribe",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.STT,
    )
    OPENROUTER_LYRIA_4: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/lyria-4",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_MUSIC,
    )
    OPENROUTER_GPT_IMAGE_2_6_SUNBURST: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-image-2.6-sunburst",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    OPENROUTER_GEMINI_NANO_BANANA_3: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-nano-banana-3",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    OPENROUTER_FLUX_3_1_IMAGE: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.BLACK_FOREST_LABS,
        code="black-forest-labs/flux-3-1-image",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    OPENROUTER_RECRAFT_V4_1_FLASH: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.RECRAFT,
        code="recraft/recraft-v4.1-flash",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    OPENROUTER_REMOVE_BACKGROUND: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.RECRAFT,
        code="recraft/remove-background",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.IMAGE_TO_IMAGE,
    )
    OPENROUTER_VEO_3_1: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/veo-3.1",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    OPENROUTER_SEEDANCE_2_6: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.BYTEDANCE,
        code="bytedance/seedance-2.6",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    OPENROUTER_FLUX_3_1_VIDEO: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.BLACK_FOREST_LABS,
        code="black-forest-labs/flux-3-1-video",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    OPENROUTER_GEN_4_5: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.RUNWAY,
        code="runway/gen-4.5",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    OPENROUTER_ALEPH_2: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.RUNWAY,
        code="runway/aleph-2",
        client_provider=LLMProvider.OPENROUTER,
        model_type=ModelType.VIDEO_TO_VIDEO,
    )
    # vercel
    VERCEL_CLAUDE_FABLE_5_2: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-fable-5.2",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_CLAUDE_OPUS_5_5: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-opus-5.5",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_CLAUDE_SONNET_5_5: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-sonnet-5.5",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_CLAUDE_HAIKU_5_5: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ANTHROPIC,
        code="anthropic/claude-haiku-5.5",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_GPT_6_2_ASTRA: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-6.2-astra",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_GPT_6_1_SOL: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-6.1-sol",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_GPT_6_LUNA: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-6-luna",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_GPT_4O_MINI: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-4o-mini",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_GEMINI_4_NEON: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-4-neon",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_GEMINI_3_8_FLASH: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-3.8-flash",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_DEEPSEEK_V4_1_FLASH: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.DEEPSEEK,
        code="deepseek/deepseek-v4.1-flash",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_MISTRAL_LARGE_4: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.MISTRAL,
        code="mistral/mistral-large-4",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_MUSE_SPARK_1_3: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.META,
        code="meta/muse-spark-1.3",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_KIMI_K3_1_PRO: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.MOONSHOT,
        code="moonshotai/kimi-k3.1-pro",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_QWEN4_MAX: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.QWEN,
        code="alibaba/qwen4-max",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT,
    )
    VERCEL_GEMINI_DECISION_2: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-decision-2",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.DECISION,
    )
    VERCEL_DECISION_1_1: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.MICROSOFT,
        code="microsoft/decision-1.1",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.DECISION,
    )
    VERCEL_GPT_6_LUNA_DECISIONS: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-6-luna-decisions",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.DECISION,
    )
    VERCEL_PPLX_DECIDER_V1_3: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.PERPLEXITY,
        code="perplexity/pplx-decider-v1.3",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.DECISION,
    )
    VERCEL_PPLX_DECIDER_FLASH_V1_3: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.PERPLEXITY,
        code="perplexity/pplx-decider-flash-v1.3",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.DECISION,
    )
    VERCEL_TEXT_EMBEDDING_3_LARGE: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="openai/text-embedding-3-large",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.EMBEDDING,
    )
    VERCEL_TEXT_EMBEDDING_3_SMALL: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="openai/text-embedding-3-small",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.EMBEDDING,
    )
    VERCEL_GEMINI_EMBEDDING_2: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-embedding-2",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.EMBEDDING,
    )
    VERCEL_EMBED_V5_0_PRO: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.COHERE,
        code="cohere/embed-v5.0-pro",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.EMBEDDING,
    )
    VERCEL_VOYAGE_4_LARGE: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.VOYAGE,
        code="voyage/voyage-4-large",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.EMBEDDING,
    )
    VERCEL_RERANK_V5_PRO: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.COHERE,
        code="cohere/rerank-v5-pro",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.RERANKING,
    )
    VERCEL_RERANK_V5_FAST: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.COHERE,
        code="cohere/rerank-v5-fast",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.RERANKING,
    )
    VERCEL_RERANK_3: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.VOYAGE,
        code="voyage/rerank-3",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.RERANKING,
    )
    VERCEL_RERANK_3_LITE: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.VOYAGE,
        code="voyage/rerank-3-lite",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.RERANKING,
    )
    VERCEL_EXTRACT_1: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.SCALEDOWN,
        code="scaledown/extract-1",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.EXTRACTION,
    )
    VERCEL_ELEVEN_V4: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ELEVENLABS,
        code="elevenlabs/eleven-v4",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TTS,
    )
    VERCEL_ELEVEN_V4_TURBO: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ELEVENLABS,
        code="elevenlabs/eleven-v4-turbo",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TTS,
    )
    VERCEL_GEMINI_3_8_FLASH_TTS: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-3.8-flash-tts",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TTS,
    )
    VERCEL_TTS_1: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="openai/tts-1",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TTS,
    )
    VERCEL_SCRIBE_V2: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ELEVENLABS,
        code="elevenlabs/scribe-v2",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.STT,
    )
    VERCEL_STT_3_7: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ASSEMBLYAI,
        code="assemblyai/stt-3.7",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.STT,
    )
    VERCEL_GEMINI_3_5_TRANSCRIBE: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-3.5-transcribe",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.STT,
    )
    VERCEL_GPT_TRANSCRIBE: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-transcribe",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.STT,
    )
    VERCEL_GPT_LIVE_1_1: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-live-1.1",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.SPEECH_TO_SPEECH,
    )
    VERCEL_GEMINI_3_8_LIVE: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/gemini-3.8-live",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.SPEECH_TO_SPEECH,
    )
    VERCEL_MUSIC_V2_5: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.ELEVENLABS,
        code="elevenlabs/music-v2.5",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_MUSIC,
    )
    VERCEL_GPT_IMAGE_2_6_SUNBURST: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.OPENAI,
        code="openai/gpt-image-2.6-sunburst",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    VERCEL_FLUX_3_1_IMAGE: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.BLACK_FOREST_LABS,
        code="bfl/flux-3.1-image",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    VERCEL_RECRAFT_V4_1_FLASH: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.RECRAFT,
        code="recraft/recraft-v4.1-flash",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_IMAGE,
    )
    VERCEL_VEO_3_1_GENERATE_001: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.GOOGLE,
        code="google/veo-3.1-generate-001",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    VERCEL_SEEDANCE_2_6: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.BYTEDANCE,
        code="bytedance/seedance-2.6",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    VERCEL_FLUX_3_1_VIDEO: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.BLACK_FOREST_LABS,
        code="bfl/flux-3.1-video",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    VERCEL_KLING_V3_0_T2V: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.KLING,
        code="klingai/kling-v3.0-t2v",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.TEXT_TO_VIDEO,
    )
    VERCEL_KLING_V3_0_I2V: Final[ModelDTO] = ModelDTO(
        model_provider=ModelProvider.KLING,
        code="klingai/kling-v3.0-i2v",
        client_provider=LLMProvider.VERCEL,
        model_type=ModelType.IMAGE_TO_VIDEO,
    )

    @property
    def entity(self) -> str:
        return "LLMModels"
