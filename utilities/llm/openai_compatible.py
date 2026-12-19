from utilities.llm.openai import OpenAILLMUtility


class DeepSeekLLMUtility(OpenAILLMUtility):
    provider: str = "deepseek"
    api_url: str = "https://api.deepseek.com/v1/chat/completions"
    key_names: tuple[str, ...] = ("DEEPSEEK_API_KEY",)
    default_model: str = "deepseek-chat"
    max_tokens_field: str = "max_tokens"


class GrokLLMUtility(OpenAILLMUtility):
    provider: str = "grok"
    api_url: str = "https://api.x.ai/v1/chat/completions"
    key_names: tuple[str, ...] = ("XAI_API_KEY", "GROK_API_KEY")
    default_model: str = "grok-2-latest"
    max_tokens_field: str = "max_tokens"


class KimiLLMUtility(OpenAILLMUtility):
    provider: str = "kimi"
    api_url: str = "https://api.moonshot.cn/v1/chat/completions"
    key_names: tuple[str, ...] = ("KIMI_API_KEY",)
    default_model: str = "moonshot-v1-8k"
    max_tokens_field: str = "max_tokens"


class MiniMaxLLMUtility(OpenAILLMUtility):
    provider: str = "minimax"
    api_url: str = "https://api.minimax.chat/v1/text/chatcompletion_v2"
    key_names: tuple[str, ...] = ("MINIMAX_API_KEY",)
    default_model: str = "abab6.5-chat"
    max_tokens_field: str = "max_tokens"


class GLMLLMUtility(OpenAILLMUtility):
    provider: str = "glm"
    api_url: str = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    key_names: tuple[str, ...] = ("GLM_API_KEY",)
    default_model: str = "glm-4"
    max_tokens_field: str = "max_tokens"


class NemotronLLMUtility(OpenAILLMUtility):
    provider: str = "nemotron"
    api_url: str = "https://integrate.api.nvidia.com/v1/chat/completions"
    key_names: tuple[str, ...] = ("NVIDIA_API_KEY", "NEMOTRON_API_KEY")
    default_model: str = "nvidia/nemotron-4-340b-instruct"
    max_tokens_field: str = "max_tokens"


class XiaomiLLMUtility(OpenAILLMUtility):
    provider: str = "xiaomi"
    api_url: str = "https://api.xiaomi.com/v1/chat/completions"
    key_names: tuple[str, ...] = ("XIAOMI_API_KEY",)
    default_model: str = "mimax-v1"
    max_tokens_field: str = "max_tokens"


class OpenRouterLLMUtility(OpenAILLMUtility):
    provider: str = "openrouter"
    api_url: str = "https://openrouter.ai/api/v1/chat/completions"
    key_names: tuple[str, ...] = ("OPENROUTER_API_KEY",)
    default_model: str = "qwen/qwen3.7-flash"
    max_tokens_field: str = "max_tokens"


class VercelGatewayLLMUtility(OpenAILLMUtility):
    provider: str = "vercel_gateway"
    api_url: str = "https://ai-gateway.vercel.sh/v1/chat/completions"
    key_names: tuple[str, ...] = ("VERCEL_AI_GATEWAY_API_KEY", "AI_GATEWAY_API_KEY")
    default_model: str = "openai/gpt-4o-mini"
    max_tokens_field: str = "max_tokens"
