# Add GLM-4.6 AI Provider Support

## Why
The current AI service has placeholder streaming logic and only supports OpenAI and Anthropic SDKs in the configuration. Users need support for ZhipuAI's GLM-4.6 model, which provides competitive deep-thinking capabilities similar to DeepSeek and is widely used in the Chinese AI ecosystem.

## What Changes
- Add ZhipuAI SDK to Python AI service dependencies
- Implement GLM-4.6 client adapter following the existing provider pattern
- Update environment configuration to support GLM-4.6 API credentials
- Enhance streaming response handler to work with GLM-4.6's SSE format
- Add provider selection logic to route requests to GLM-4.6, OpenAI, or Anthropic
- Maintain backward compatibility with existing OpenAI/Anthropic configuration

## Impact
- Affected specs:
  - `glm4-integration` (new capability)
- Affected code:
  - `ai-service/main.py` - Add GLM-4.6 provider routing
  - `ai-service/requirements.txt` - Add zhipuai SDK
  - `ai-service/.env` - Add GLM_API_KEY configuration
  - `ai-service/src/providers/` (new) - Provider abstraction layer
  - `ai-service/src/providers/glm4.py` (new) - GLM-4.6 implementation
  - `ai-service/src/providers/openai_provider.py` (new) - OpenAI wrapper
  - `ai-service/src/providers/anthropic_provider.py` (new) - Anthropic wrapper
  - `ai-service/src/providers/base.py` (new) - Base provider interface
- External dependencies:
  - zhipuai Python SDK (官方智谱AI SDK)
  - Compatible with existing OpenAI and Anthropic SDKs
- No changes required to:
  - Frontend application
  - Backend API
  - Database schema
  - Existing conversation/message flows
