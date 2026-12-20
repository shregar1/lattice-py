from utilities.llm.openai import OpenAILLMUtility


class NvidiaLLMUtility(OpenAILLMUtility):
    provider: str = "nvidia"
    api_url: str = "https://integrate.api.nvidia.com/v1/chat/completions"
    key_names: tuple[str, ...] = ("NVIDIA_API_KEY", "NEMOTRON_API_KEY")
    default_model: str = "nvidia/nemotron-4-340b-instruct"
    max_tokens_field: str = "max_tokens"
