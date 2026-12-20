from utilities.llm.openai import OpenAILLMUtility


class GrokLLMUtility(OpenAILLMUtility):
    provider: str = "grok"
    api_url: str = "https://api.x.ai/v1/chat/completions"
    key_names: tuple[str, ...] = ("XAI_API_KEY", "GROK_API_KEY")
    default_model: str = "grok-2-latest"
    max_tokens_field: str = "max_tokens"
