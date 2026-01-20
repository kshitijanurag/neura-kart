from validate_api_keys import validate_api_keys


class LLMClient:
    def __init__(self, provider="gemini", model="gemini-1.5-flash"):
        self.provider = provider
        self.model = model
        self.api_key = validate_api_keys(provider)
