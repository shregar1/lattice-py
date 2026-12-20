from utilities.llm.openai import OpenAILLMUtility


class OpenRouterLLMUtility(OpenAILLMUtility):
    provider: str = "openrouter"
    api_url: str = "https://openrouter.ai/api/v1/chat/completions"
    key_names: tuple[str, ...] = ("OPENROUTER_API_KEY",)
    default_model: str = "qwen/qwen3.7-flash"
    max_tokens_field: str = "max_tokens"
