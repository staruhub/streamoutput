"""Base provider interface for AI models."""
from abc import ABC, abstractmethod
from typing import AsyncGenerator, List, Dict, Any


class AIProvider(ABC):
    """Abstract base class for AI providers."""

    @abstractmethod
    async def stream_chat(
        self,
        messages: List[Dict[str, str]],
        deep_thinking: bool = False,
        **kwargs
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Stream chat responses from the AI model.

        Args:
            messages: List of message dicts with 'role' and 'content'
            deep_thinking: Enable deep thinking/reasoning mode
            **kwargs: Provider-specific additional arguments

        Yields:
            Dict with keys:
                - type: "content" | "thinking" | "done" | "error"
                - text: The text content (optional for "done")
                - code: Error code (optional, for "error" type)
        """
        pass

    @abstractmethod
    def get_model_name(self, deep_thinking: bool) -> str:
        """
        Get the appropriate model name for the given mode.

        Args:
            deep_thinking: Whether deep thinking mode is enabled

        Returns:
            str: Model name/identifier
        """
        pass
