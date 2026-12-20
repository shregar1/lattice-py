from utilities.llm.openai import OpenAILLMUtility


class MiniMaxLLMUtility(OpenAILLMUtility):
    provider: str = "minimax"
    api_url: str = "https://api.minimax.chat/v1/text/chatcompletion_v2"
    key_names: tuple[str, ...] = ("MINIMAX_API_KEY",)
    default_model: str = "abab6.5-chat"
    max_tokens_field: str = "max_tokens"
