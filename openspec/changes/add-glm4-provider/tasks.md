# Tasks for Add GLM-4.6 Provider

## Phase 1: Provider Abstraction Setup

### 1.1 Create Provider Infrastructure
- [ ] Create `ai-service/src/` directory structure
- [ ] Create `ai-service/src/providers/` directory
- [ ] Create `ai-service/src/providers/__init__.py` with provider factory
- [ ] Define base provider interface in `ai-service/src/providers/base.py`
- [ ] Create provider configuration module `ai-service/src/config.py`
- **Validation:** Import statements work, base class is abstract

### 1.2 Define Provider Interface
- [ ] Add `AIProvider` abstract base class with `stream_chat()` method
- [ ] Define unified event format types (content, thinking, done, error)
- [ ] Add `get_model_name()` abstract method
- [ ] Add provider initialization interface
- [ ] Document interface contract in docstrings
- **Validation:** Base class cannot be instantiated, methods are abstract

## Phase 2: GLM-4.6 Implementation

### 2.1 Add GLM-4.6 Dependencies
- [ ] Add `zhipuai` to `ai-service/requirements.txt`
- [ ] Update Python dependencies with pip install
- [ ] Verify zhipuai SDK version compatibility with Python 3.13
- [ ] Add `GLM_API_KEY` to `ai-service/.env.example`
- [ ] Add `GLM_MODEL` configuration to `.env.example`
- **Validation:** `pip list | grep zhipuai` shows installed package

### 2.2 Implement GLM-4.6 Provider
- [ ] Create `ai-service/src/providers/glm4.py`
- [ ] Implement `GLM4Provider` class inheriting from `AIProvider`
- [ ] Add ZhipuAI client initialization with API key from env
- [ ] Implement `stream_chat()` method with streaming support
- [ ] Add message format conversion (internal -> GLM-4.6 API format)
- [ ] Implement response parsing and unified event generation
- **Validation:** Provider can be instantiated with valid API key

### 2.3 Implement Deep Thinking Support
- [ ] Add deep-thinking mode detection in `stream_chat()`
- [ ] Pass `think=True` parameter to GLM-4.6 API when enabled
- [ ] Parse thinking process from API response
- [ ] Emit thinking events as `{"type": "thinking", "text": "..."}`
- [ ] Emit content events as `{"type": "content", "text": "..."}`
- [ ] Emit completion event as `{"type": "done"}`
- **Validation:** Deep-thinking request returns both thinking and content events

### 2.4 Add Error Handling
- [ ] Wrap API calls in try-except blocks
- [ ] Handle network errors with user-friendly messages
- [ ] Handle authentication errors (invalid API key)
- [ ] Handle rate limit errors with retry suggestion
- [ ] Handle timeout errors
- [ ] Emit error events in unified format
- **Validation:** Invalid API key produces clear error message

### 2.5 Model Selection Logic
- [ ] Implement `get_model_name()` method
- [ ] Return `glm-4-plus` for deep-thinking mode
- [ ] Return `glm-4-flash` or configured model for normal mode
- [ ] Read model override from environment variable `GLM_MODEL`
- **Validation:** Correct model is selected based on deep_thinking flag

## Phase 3: Provider Factory and Routing

### 3.1 Implement Provider Factory
- [ ] Create `get_provider()` function in `ai-service/src/providers/__init__.py`
- [ ] Read `AI_PROVIDER` environment variable
- [ ] Return GLM4Provider instance when `AI_PROVIDER=glm4`
- [ ] Add provider caching/singleton pattern (optional)
- [ ] Add fallback to default provider if env var not set
- [ ] Log active provider on initialization
- **Validation:** Calling `get_provider()` returns correct provider instance

### 3.2 Update Main Application
- [ ] Import provider factory in `ai-service/main.py`
- [ ] Replace placeholder streaming logic with provider routing
- [ ] Call `provider.stream_chat()` in `/chat/stream` endpoint
- [ ] Convert provider events to SSE format (`data: {json}\n\n`)
- [ ] Maintain existing API contract (request/response format)
- [ ] Keep health check endpoint unchanged
- **Validation:** `/chat/stream` endpoint uses provider, returns valid SSE

### 3.3 Environment Configuration
- [ ] Update `ai-service/.env` with GLM-4.6 settings
- [ ] Add `AI_PROVIDER=glm4` configuration
- [ ] Add `GLM_API_KEY=your_key_here` placeholder
- [ ] Add `GLM_MODEL=glm-4-plus` default
- [ ] Document configuration options in comments
- **Validation:** Service starts with valid configuration

## Phase 4: OpenAI and Anthropic Provider Wrappers (Optional for v1)

### 4.1 Create OpenAI Provider Wrapper
- [ ] Create `ai-service/src/providers/openai_provider.py`
- [ ] Implement `OpenAIProvider` class inheriting from `AIProvider`
- [ ] Wrap existing OpenAI SDK calls in provider interface
- [ ] Convert OpenAI streaming format to unified format
- [ ] Add `AI_PROVIDER=openai` support in factory
- **Validation:** OpenAI provider works with existing API key

### 4.2 Create Anthropic Provider Wrapper
- [ ] Create `ai-service/src/providers/anthropic_provider.py`
- [ ] Implement `AnthropicProvider` class inheriting from `AIProvider`
- [ ] Wrap existing Anthropic SDK calls in provider interface
- [ ] Convert Anthropic streaming format to unified format
- [ ] Add `AI_PROVIDER=anthropic` support in factory
- **Validation:** Anthropic provider works with existing API key

## Phase 5: Testing and Validation

### 5.1 Unit Tests
- [ ] Test provider factory returns correct provider based on env var
- [ ] Test GLM4Provider message format conversion
- [ ] Test unified event format generation
- [ ] Test error handling for various failure scenarios
- [ ] Test model selection logic (deep-thinking vs normal)
- **Validation:** All unit tests pass

### 5.2 Integration Tests
- [ ] Test end-to-end streaming from GLM-4.6 API to SSE output
- [ ] Test deep-thinking mode activates correctly
- [ ] Test provider switching by changing env var
- [ ] Test error responses are properly formatted
- [ ] Test API key validation
- **Validation:** All integration tests pass

### 5.3 Manual Testing
- [ ] Test basic chat with GLM-4.6 (non-thinking mode)
- [ ] Test deep-thinking chat with visible thinking process
- [ ] Test with invalid API key - verify error message
- [ ] Test with network disconnection - verify graceful handling
- [ ] Test switching between providers (if implemented)
- [ ] Verify streaming performance (<2s first token)
- **Validation:** All manual test scenarios complete successfully

## Phase 6: Documentation and Polish

### 6.1 Update Documentation
- [ ] Update `README.md` with GLM-4.6 setup instructions
- [ ] Document provider configuration in README
- [ ] Add GLM-4.6 API key acquisition instructions
- [ ] Document provider switching process
- [ ] Update environment variable reference
- **Validation:** New developer can set up GLM-4.6 following README

### 6.2 Code Cleanup
- [ ] Remove or deprecate placeholder streaming code
- [ ] Add comprehensive code comments
- [ ] Ensure consistent code style (black, pylint)
- [ ] Add type hints to all provider methods
- [ ] Remove unused imports
- **Validation:** Code passes linting, type checking

## Dependencies & Sequencing

**Critical Path:**
1. Phase 1 (Provider Abstraction) must complete before Phase 2
2. Phase 2 (GLM-4.6 Implementation) must complete before Phase 3
3. Phase 3 (Provider Factory) must complete before Phase 5 (Testing)
4. Phase 4 (Other Providers) is optional for v1, can be done in parallel with testing

**Parallelizable Work:**
- Phase 1.1 and 1.2 can be done together
- Phase 2.2, 2.3, 2.4 can be partially parallelized (different developers)
- Phase 4.1 and 4.2 can be done in parallel
- Phase 5.1, 5.2, 5.3 can overlap

**Minimum Viable Implementation:**
To have a working GLM-4.6 integration, complete:
- Phase 1 (Provider abstraction)
- Phase 2 (GLM-4.6 implementation)
- Phase 3 (Provider routing)
- Phase 5.3 (Manual testing)

This gets you a functional GLM-4.6 provider. Phases 4, 5.1-5.2, and 6 can be added iteratively.

## Validation Checkpoints

After each phase, verify:
- **Phase 1:** Can import provider base class, factory exists
- **Phase 2:** GLM-4.6 provider can stream responses with valid API key
- **Phase 3:** `/chat/stream` endpoint routes to GLM-4.6 and streams correctly
- **Phase 4:** Multiple providers work interchangeably
- **Phase 5:** All tests pass, no regressions
- **Phase 6:** Documentation is clear and complete

## Estimated Effort

- **Phase 1:** 2-3 hours (architecture design + base implementation)
- **Phase 2:** 4-5 hours (GLM-4.6 integration + deep-thinking + error handling)
- **Phase 3:** 2-3 hours (routing + main.py updates)
- **Phase 4:** 3-4 hours (optional, other provider wrappers)
- **Phase 5:** 3-4 hours (comprehensive testing)
- **Phase 6:** 1-2 hours (documentation + cleanup)

**Total:** 15-21 hours (10-15 hours for MVP without Phase 4)
