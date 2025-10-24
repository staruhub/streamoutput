# Design: Add GLM-4.6 Provider Support

## Context
The Python AI service currently has a basic streaming stub but needs real LLM integration. Rather than implementing only one provider, we should create a provider abstraction pattern that supports multiple AI providers (GLM-4.6, OpenAI, Anthropic) with a consistent interface.

**Constraints:**
- Must maintain existing API contract (`/chat/stream` endpoint)
- Provider selection should be configurable via environment variables
- Each provider has different SDK interfaces and streaming formats
- Need to support deep-thinking mode across all providers

**Stakeholders:**
- End users seeking AI assistance from different models
- Developers needing to switch providers easily
- Future maintainers adding new providers

## Goals / Non-Goals

**Goals:**
- Add GLM-4.6 as a fully functional AI provider
- Create provider abstraction for clean architecture
- Support provider selection via configuration
- Maintain consistent streaming format across providers
- Enable deep-thinking mode for GLM-4.6
- Keep existing API contract unchanged

**Non-Goals:**
- Multi-provider responses in single conversation (v1)
- Provider-specific UI features
- Automatic provider failover/load balancing
- Provider cost optimization or rate limiting
- Fine-tuning or model customization

## Decisions

### Decision 1: Provider Abstraction Pattern
**Choice:** Create abstract base provider class with concrete implementations

**Rationale:**
- Enables consistent interface across different provider SDKs
- Makes adding new providers straightforward
- Isolates provider-specific logic from routing layer
- Facilitates testing with mock providers

**Alternatives Considered:**
- Direct SDK calls in main.py: Rejected due to tight coupling
- Separate microservices per provider: Overkill for current scale
- Function-based approach: Less maintainable as providers grow

### Decision 2: GLM-4.6 SDK Selection
**Choice:** Use official ZhipuAI Python SDK (`zhipuai`)

**Rationale:**
- Official SDK maintained by ZhipuAI team
- Well-documented with Chinese and English docs
- Supports streaming responses natively
- Compatible with Python 3.13
- Active development and community support

**Alternatives Considered:**
- Direct HTTP client implementation: More work, harder to maintain
- Unofficial community SDKs: Less reliable, documentation gaps

### Decision 3: Provider Selection Mechanism
**Choice:** Environment variable `AI_PROVIDER` with values: `glm4`, `openai`, `anthropic`

**Rationale:**
- Simple configuration change without code modification
- Clear and explicit provider selection
- Easy to override in different environments
- Supports future per-request provider selection

**Alternatives Considered:**
- Model name-based routing: Ambiguous, requires mapping table
- Request parameter: Exposes internals to frontend
- Database configuration: Overcomplicated for single-provider setup

### Decision 4: Streaming Format Unification
**Choice:** Convert all provider SSE streams to unified format: `data: {content}\n\n`

**Rationale:**
- Frontend has single parsing logic
- Provider differences abstracted away
- Easy to add metadata in future (thinking status, tokens, etc.)
- Compatible with existing SSE consumers

**Format:**
```
data: {"type": "content", "text": "response chunk"}\n\n
data: {"type": "thinking", "text": "思考过程..."}\n\n
data: {"type": "done"}\n\n
```

### Decision 5: Deep Thinking Implementation
**Choice:** Provider-specific deep-thinking parameter mapping

**GLM-4.6 Deep Thinking:**
- Use model `glm-4-plus` or `glm-4-air` with `think` parameter
- Thinking process returned in separate SSE events

**OpenAI Deep Thinking:**
- Use `o1` series models with extended timeout
- Chain-of-thought in system message

**Anthropic Deep Thinking:**
- Extended `thinking` parameter in beta API
- Or use Claude 3 Opus with structured prompting

## Architecture

### Provider Interface (base.py)

```python
from abc import ABC, abstractmethod
from typing import AsyncGenerator, List, Dict, Any

class AIProvider(ABC):
    @abstractmethod
    async def stream_chat(
        self,
        messages: List[Dict[str, str]],
        deep_thinking: bool = False,
        **kwargs
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Stream chat responses.

        Yields:
            Dict with keys: type ("content"|"thinking"|"done"), text (optional)
        """
        pass

    @abstractmethod
    def get_model_name(self, deep_thinking: bool) -> str:
        """Return appropriate model name for mode"""
        pass
```

### Directory Structure

```
ai-service/
├── src/
│   ├── providers/
│   │   ├── __init__.py
│   │   ├── base.py           # Abstract base class
│   │   ├── glm4.py           # GLM-4.6 implementation
│   │   ├── openai_provider.py # OpenAI wrapper
│   │   └── anthropic_provider.py # Anthropic wrapper
│   └── config.py             # Provider configuration
├── main.py                   # Updated with provider routing
└── requirements.txt          # Add zhipuai
```

### Provider Routing Logic

```python
# In main.py
from src.providers import get_provider

@app.post("/chat/stream")
async def stream_chat(request: ChatRequest):
    provider = get_provider()  # From env: AI_PROVIDER

    async def generate_stream():
        async for event in provider.stream_chat(
            messages=[msg.dict() for msg in request.messages],
            deep_thinking=request.deep_thinking
        ):
            yield f"data: {json.dumps(event)}\n\n"

    return StreamingResponse(...)
```

## GLM-4.6 Integration Details

### API Documentation Reference
- Official docs: https://open.bigmodel.cn/dev/api
- Model list: https://open.bigmodel.cn/dev/howuse/model
- Streaming guide: https://open.bigmodel.cn/dev/howuse/stream

### Recommended Models
- **Standard**: `glm-4-plus` - Latest flagship model
- **Fast**: `glm-4-flash` - Low latency variant
- **Deep Thinking**: `glm-4-plus` with `think=True`

### Authentication
```python
from zhipuai import ZhipuAI

client = ZhipuAI(api_key=os.getenv("GLM_API_KEY"))
```

### Streaming Format
GLM-4.6 returns SSE events with this structure:
```json
{
  "choices": [{
    "delta": {
      "role": "assistant",
      "content": "chunk text"
    }
  }],
  "usage": {...}
}
```

### Deep Thinking Mode
When `think=True`, GLM-4.6 returns thinking process:
```python
response = client.chat.completions.create(
    model="glm-4-plus",
    messages=messages,
    stream=True,
    think=True  # Enable deep thinking
)
```

Response includes thinking steps before final answer.

## Risks / Trade-offs

### Risk: Provider API Changes
**Mitigation:**
- Pin SDK versions in requirements.txt
- Monitor provider changelog
- Version provider implementations separately
- Add integration tests per provider

### Risk: Different Provider Capabilities
**Mitigation:**
- Document capability matrix (thinking, vision, tools, etc.)
- Graceful degradation for unsupported features
- Clear error messages when feature unavailable

### Risk: Latency Differences
**Mitigation:**
- Set appropriate timeouts per provider
- Show thinking indicator during deep-thinking mode
- Support request cancellation/abort

### Trade-off: Abstraction vs Provider Features
**Decision:** Start with common denominator (text chat + streaming)
- Lose provider-specific features initially (vision, tools)
- Gain clean architecture and easy provider switching
- Can add provider-specific features in v2 via capability flags

## Migration Plan

### Phase 1: Provider Abstraction (Prerequisite)
1. Create `src/providers/` directory structure
2. Define `AIProvider` base class in `base.py`
3. Implement `get_provider()` factory function
4. No changes to API contract yet

### Phase 2: GLM-4.6 Integration
1. Add `zhipuai` to requirements.txt
2. Implement `GLM4Provider` class
3. Add GLM_API_KEY to environment configuration
4. Test GLM-4.6 streaming and deep-thinking

### Phase 3: Refactor Existing Providers
1. Create `OpenAIProvider` wrapper
2. Create `AnthropicProvider` wrapper
3. Update main.py to use provider abstraction
4. Maintain backward compatibility with existing env vars

### Phase 4: Validation & Documentation
1. Test all three providers
2. Document provider switching in README
3. Add provider-specific environment variables
4. Update quickstart guide

### Rollback Strategy
- Git-based rollback for any phase
- Provider abstraction is additive (no breaking changes)
- Can disable specific providers via configuration
- Existing placeholder logic remains as fallback

## Open Questions

1. **Should we support multiple providers simultaneously?**
   - Allow per-conversation provider selection?
   - Or single global provider setting?
   - **Decision:** Start with global, add per-conversation in v2

2. **How to handle provider-specific errors?**
   - Retry logic?
   - Automatic fallback to different provider?
   - **Decision:** Return clear errors, let user retry manually

3. **Token counting and cost tracking?**
   - Different providers have different pricing
   - Track usage per provider?
   - **Decision:** Defer to future iteration, focus on functionality first

4. **API key management?**
   - Support multiple keys per provider?
   - Key rotation?
   - **Decision:** Single key per provider for v1, add key management in v2
