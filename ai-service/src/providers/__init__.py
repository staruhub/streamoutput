"""Provider abstraction for multiple AI providers."""
from .base import AIProvider
from .glm4 import GLM4Provider
import os


def get_provider() -> AIProvider:
    """
    Factory function to get the configured AI provider.

    Returns:
        AIProvider: Instance of the configured provider

    Raises:
        ValueError: If provider is not configured or unknown
    """
    provider_name = os.getenv("AI_PROVIDER", "glm4").lower()

    if provider_name == "glm4":
        return GLM4Provider()
    # elif provider_name == "openai":
    #     from .openai_provider import OpenAIProvider
    #     return OpenAIProvider()
    # elif provider_name == "anthropic":
    #     from .anthropic_provider import AnthropicProvider
    #     return AnthropicProvider()
    else:
        raise ValueError(
            f"Unknown AI provider: {provider_name}. "
            f"Supported providers: glm4, openai, anthropic"
        )


__all__ = ["AIProvider", "GLM4Provider", "get_provider"]
