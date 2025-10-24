# GLM-4.6 Integration

## ADDED Requirements

### Requirement: Provider Abstraction
The AI service SHALL implement a provider abstraction layer that allows multiple AI providers (GLM-4.6, OpenAI, Anthropic) to be used interchangeably through a common interface.

#### Scenario: Provider selection via configuration
- **WHEN** AI service is configured with `AI_PROVIDER=glm4`
- **THEN** requests MUST be routed to GLM-4.6 provider implementation
- **AND** provider factory returns GLM4Provider instance

#### Scenario: Provider interface consistency
- **WHEN** calling `stream_chat(messages, deep_thinking)` on any provider
- **THEN** response stream MUST yield events in unified format
- **AND** format MUST be: `{"type": "content"|"thinking"|"done", "text": "..."}`

#### Scenario: Missing provider configuration
- **WHEN** `AI_PROVIDER` environment variable is not set
- **THEN** service SHOULD default to specified provider (e.g., `openai`)
- **AND** warning MUST be logged about using default provider

---

### Requirement: GLM-4.6 SDK Integration
The AI service SHALL integrate the official ZhipuAI SDK (`zhipuai`) to support GLM-4.6 model interactions with streaming responses.

#### Scenario: GLM-4.6 basic streaming
- **WHEN** GLM-4.6 provider receives chat request with messages
- **THEN** response MUST stream text chunks in real-time via ZhipuAI API
- **AND** each chunk MUST be yielded as `{"type": "content", "text": "chunk"}`
- **AND** final event MUST be `{"type": "done"}`

#### Scenario: GLM-4.6 deep thinking mode
- **WHEN** chat request has `deep_thinking=True`
- **THEN** provider MUST call ZhipuAI API with `think=True` parameter
- **AND** thinking process chunks MUST be yielded as `{"type": "thinking", "text": "..."}`
- **AND** final answer chunks MUST be yielded as `{"type": "content", "text": "..."}`

#### Scenario: GLM-4.6 authentication
- **WHEN** GLM-4.6 provider initializes
- **THEN** it MUST authenticate using `GLM_API_KEY` environment variable
- **AND** MUST raise clear error if API key is invalid or missing

#### Scenario: GLM-4.6 error handling
- **WHEN** GLM-4.6 API request fails (network error, rate limit, etc.)
- **THEN** provider MUST yield error event: `{"type": "error", "text": "User-friendly message"}`
- **AND** MUST NOT crash the entire service
- **AND** SHOULD log detailed error information for debugging

---

### Requirement: Unified Streaming Format
All provider implementations SHALL convert their native streaming formats into a unified SSE format for consistent frontend consumption.

#### Scenario: Content event format
- **WHEN** any provider streams content text
- **THEN** each SSE event MUST follow format: `data: {"type": "content", "text": "chunk text"}\n\n`

#### Scenario: Thinking event format
- **WHEN** provider emits thinking process (deep-thinking mode)
- **THEN** events MUST follow format: `data: {"type": "thinking", "text": "thinking step"}\n\n`

#### Scenario: Completion event
- **WHEN** provider completes response generation
- **THEN** MUST emit: `data: {"type": "done"}\n\n`

#### Scenario: Error event format
- **WHEN** error occurs during streaming
- **THEN** event MUST follow format: `data: {"type": "error", "text": "error message", "code": "ERROR_CODE"}\n\n`

---

### Requirement: Multi-Provider Configuration
The AI service SHALL support configuration of multiple provider API keys and selection through environment variables.

#### Scenario: GLM-4.6 configuration
- **WHEN** environment contains `AI_PROVIDER=glm4` and `GLM_API_KEY=<key>`
- **THEN** service MUST use GLM-4.6 as active provider
- **AND** MUST use specified API key and model

#### Scenario: Provider switching
- **WHEN** `AI_PROVIDER` environment variable is changed
- **THEN** service MUST use newly specified provider
- **AND** MAY require service restart (documented in configuration guide)

#### Scenario: Missing API key validation
- **WHEN** `AI_PROVIDER=glm4` but `GLM_API_KEY` is not set
- **THEN** service MUST raise configuration error on startup
- **AND** MUST provide clear instructions on setting API key

---

### Requirement: Backward Compatibility
The addition of GLM-4.6 SHALL NOT break existing API contracts or require frontend changes.

#### Scenario: Existing endpoint unchanged
- **WHEN** GLM-4.6 provider is added
- **THEN** `/chat/stream` endpoint signature MUST remain unchanged
- **AND** existing request/response format MUST be preserved

#### Scenario: Placeholder replacement
- **WHEN** provider abstraction is implemented
- **THEN** placeholder streaming logic MAY be removed
- **AND** MUST be replaced with actual provider routing

---

## Dependencies

This spec depends on:
- `build-ai-chat-interface` Phase 1 completed (Python AI service infrastructure)
- Official ZhipuAI Python SDK availability
- Python 3.13 compatibility with zhipuai SDK

This spec enables:
- Real AI conversations with deep-thinking capability
- Future addition of more AI providers
- Provider-specific optimizations and features

---

## Validation Criteria

### Unit Tests Required
- Provider factory correctly selects provider based on env var
- GLM-4.6 provider correctly formats API requests
- Stream format converter produces valid unified events
- Error handling properly catches and transforms provider errors

### Integration Tests Required
- End-to-end streaming from GLM-4.6 API to SSE output
- Deep-thinking mode activates GLM-4.6 `think` parameter
- Provider switching works as documented

### Manual Testing Required
- GLM-4.6 streaming produces coherent, continuous responses
- Thinking process is visible and distinguishable from final answer
- Error messages are clear and actionable
- API key validation works correctly

---

## Success Metrics

- GLM-4.6 responses stream with <2s time to first token
- Deep-thinking mode provides visible thinking process before answer
- Provider abstraction supports adding new provider in <4 hours
- Zero breaking changes to existing `/chat/stream` API
- 100% of GLM-4.6 API errors result in user-friendly messages
