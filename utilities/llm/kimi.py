from utilities.llm.openai import OpenAILLMUtility


class KimiLLMUtility(OpenAILLMUtility):
    provider: str = "kimi"
    api_url: str = "https://api.moonshot.cn/v1/chat/completions"
    key_names: tuple[str, ...] = ("KIMI_API_KEY",)
    default_model: str = "moonshot-v1-8k"
    max_tokens_field: str = "max_tokens"
