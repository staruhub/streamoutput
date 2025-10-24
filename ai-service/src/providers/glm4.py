"""GLM-4.6 provider implementation using ZhipuAI SDK."""
import os
import json
from typing import AsyncGenerator, List, Dict, Any
from zhipuai import ZhipuAI
from .base import AIProvider


class GLM4Provider(AIProvider):
    """Provider for ZhipuAI GLM-4 models."""

    def __init__(self):
        """Initialize GLM-4 provider with API key from environment."""
        api_key = os.getenv("GLM_API_KEY")
        if not api_key:
            raise ValueError(
                "GLM_API_KEY environment variable is required. "
                "Get your API key from https://open.bigmodel.cn/"
            )

        self.client = ZhipuAI(api_key=api_key)
        self.default_model = os.getenv("GLM_MODEL", "glm-4-plus")

    def get_model_name(self, deep_thinking: bool) -> str:
        """
        Get the appropriate GLM model name.

        Args:
            deep_thinking: Enable deep thinking mode

        Returns:
            str: Model name (glm-4-plus for deep thinking, glm-4-flash for fast)
        """
        if deep_thinking:
            return "glm-4-plus"  # Best model for reasoning
        return os.getenv("GLM_MODEL", "glm-4-flash")  # Faster model for standard queries

    async def stream_chat(
        self,
        messages: List[Dict[str, str]],
        deep_thinking: bool = False,
        **kwargs
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Stream chat responses from GLM-4 API.

        Args:
            messages: List of message dicts with 'role' and 'content'
            deep_thinking: Enable deep thinking/reasoning mode
            **kwargs: Additional arguments (temperature, max_tokens, etc.)

        Yields:
            Dict with keys: type, text, code (for errors)
        """
        try:
            model = self.get_model_name(deep_thinking)

            # Prepare API parameters
            api_params = {
                "model": model,
                "messages": messages,
                "stream": True,
            }

            # Enable deep thinking mode for glm-4-plus
            if deep_thinking and model == "glm-4-plus":
                # GLM-4-plus supports extended reasoning
                api_params["temperature"] = kwargs.get("temperature", 0.7)
                api_params["max_tokens"] = kwargs.get("max_tokens", 4096)
            else:
                api_params["temperature"] = kwargs.get("temperature", 0.95)
                api_params["max_tokens"] = kwargs.get("max_tokens", 2048)

            # Call ZhipuAI API with streaming
            response = self.client.chat.completions.create(**api_params)

            # Process streaming response
            for chunk in response:
                if not chunk.choices:
                    continue

                delta = chunk.choices[0].delta

                # Handle different content types
                if hasattr(delta, 'content') and delta.content:
                    content = delta.content

                    # Check if this is thinking process (common in deep mode)
                    # GLM-4-plus may prefix thinking with markers
                    if deep_thinking and any(marker in content for marker in ['思考:', '分析:', 'Thinking:', 'Analysis:']):
                        yield {
                            "type": "thinking",
                            "text": content
                        }
                    else:
                        yield {
                            "type": "content",
                            "text": content
                        }

                # Check for finish reason
                if chunk.choices[0].finish_reason == "stop":
                    break

            # Send completion signal
            yield {"type": "done"}

        except Exception as e:
            error_message = str(e)

            # Provide user-friendly error messages
            if "invalid_api_key" in error_message.lower() or "unauthorized" in error_message.lower():
                user_message = "API密钥无效，请检查 GLM_API_KEY 配置"
                error_code = "INVALID_API_KEY"
            elif "rate_limit" in error_message.lower():
                user_message = "请求过于频繁，请稍后再试"
                error_code = "RATE_LIMIT"
            elif "timeout" in error_message.lower():
                user_message = "请求超时，请重试"
                error_code = "TIMEOUT"
            else:
                user_message = f"AI服务错误: {error_message}"
                error_code = "SERVICE_ERROR"

            # Log detailed error for debugging
            print(f"GLM-4 Provider Error: {error_message}")

            yield {
                "type": "error",
                "text": user_message,
                "code": error_code
            }
