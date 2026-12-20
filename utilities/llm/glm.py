from utilities.llm.openai import OpenAILLMUtility


class GLMLLMUtility(OpenAILLMUtility):
    provider: str = "glm"
    api_url: str = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    key_names: tuple[str, ...] = ("GLM_API_KEY",)
    default_model: str = "glm-4"
    max_tokens_field: str = "max_tokens"
