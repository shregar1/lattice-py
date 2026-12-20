from utilities.llm.openai import OpenAILLMUtility


class XiaomiLLMUtility(OpenAILLMUtility):
    provider: str = "xiaomi"
    api_url: str = "https://api.xiaomi.com/v1/chat/completions"
    key_names: tuple[str, ...] = ("XIAOMI_API_KEY",)
    default_model: str = "mimax-v1"
    max_tokens_field: str = "max_tokens"
