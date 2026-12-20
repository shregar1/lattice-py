from utilities.llm.openai import OpenAILLMUtility


class VercelGatewayLLMUtility(OpenAILLMUtility):
    provider: str = "vercel_gateway"
    api_url: str = "https://ai-gateway.vercel.sh/v1/chat/completions"
    key_names: tuple[str, ...] = ("VERCEL_AI_GATEWAY_API_KEY", "AI_GATEWAY_API_KEY")
    default_model: str = "openai/gpt-4o-mini"
    max_tokens_field: str = "max_tokens"
