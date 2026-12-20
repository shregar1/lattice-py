from utilities.llm.openai import OpenAILLMUtility


class DeepSeekLLMUtility(OpenAILLMUtility):
    provider: str = "deepseek"
    api_url: str = "https://api.deepseek.com/v1/chat/completions"
    key_names: tuple[str, ...] = ("DEEPSEEK_API_KEY",)
    default_model: str = "deepseek-chat"
    max_tokens_field: str = "max_tokens"
