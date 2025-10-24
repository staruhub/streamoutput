# Testing Implementation Design

## Context

The ChatStream project is a full-stack application with three distinct services:
1. **Frontend**: Next.js 16 with React, TypeScript, Tailwind CSS
2. **Backend**: Node.js with Express 5, TypeScript, SQLite
3. **AI Service**: Python 3.13 with FastAPI, ZhipuAI SDK

Each service requires different testing approaches and tooling. The project currently has minimal testing (only one manual test script `ai-service/test_chat.py`).

**Stakeholders**: Development team, future contributors
**Constraints**:
- Must work with existing monorepo structure
- Must not interfere with current development workflow
- Should be fast enough to run frequently during development

## Goals / Non-Goals

### Goals
- Establish testing infrastructure for all three services
- Achieve meaningful test coverage for critical paths
- Enable CI/CD automation with automated test runs
- Provide clear testing patterns and examples for future development
- Fast test execution (unit tests < 10s, integration tests < 30s, E2E < 60s)

### Non-Goals
- 100% code coverage (targeting 70-80% for critical paths)
- Performance/load testing
- Visual regression testing
- Manual QA processes
- Security penetration testing

## Decisions

### Testing Framework Selection

#### Frontend & Backend: Jest + Testing Library
**Decision**: Use Jest as the test runner with React Testing Library for component tests

**Rationale**:
- Industry standard for React/TypeScript projects
- Excellent TypeScript support with `ts-jest`
- Built-in mocking, assertions, and coverage reporting
- React Testing Library encourages testing from user perspective
- Large ecosystem and community support

**Alternatives Considered**:
- **Vitest**: Faster but less mature ecosystem, potential migration path in future
- **Mocha + Chai**: More configuration required, less integrated experience

#### AI Service: pytest
**Decision**: Use pytest with pytest-asyncio for Python testing

**Rationale**:
- De facto standard for Python testing
- Native async/await support with pytest-asyncio
- Excellent fixture system for managing test dependencies
- Rich plugin ecosystem (coverage, mocking, etc.)
- Already mentioned in project conventions (openspec/project.md:36)

**Alternatives Considered**:
- **unittest**: Standard library but more verbose, less powerful
- **nose2**: Less active development than pytest

### Test Structure

#### Frontend Tests
```
frontend/
├── src/
│   ├── components/
│   │   └── chat/
│   │       ├── ChatContainer.tsx
│   │       └── __tests__/
│   │           └── ChatContainer.test.tsx
│   ├── hooks/
│   │   └── __tests__/
│   ├── lib/
│   │   └── __tests__/
│   └── test-utils/
│       ├── test-utils.tsx (custom render with providers)
│       └── mocks.ts
├── jest.config.js
└── jest.setup.ts
```

**Decision**: Co-locate tests with source code in `__tests__/` directories

**Rationale**:
- Easy to find related tests
- Encourages writing tests alongside code
- Next.js automatically excludes `__tests__/` from build

#### Backend Tests
```
backend/
├── src/
│   ├── routes/
│   │   ├── __tests__/
│   │   │   ├── conversations.test.ts
│   │   │   └── chat.test.ts
│   ├── models/
│   │   └── __tests__/
│   ├── db/
│   │   └── __tests__/
│   └── test-utils/
│       ├── setup.ts
│       └── test-db.ts
├── jest.config.js
└── jest.setup.ts
```

**Decision**: Use supertest for API endpoint testing

**Rationale**:
- Express-specific testing library
- Simulates HTTP requests without starting server
- Clean assertion API

#### AI Service Tests
```
ai-service/
├── tests/
│   ├── unit/
│   │   └── test_providers.py
│   ├── integration/
│   │   └── test_api.py
│   └── fixtures/
│       └── mock_responses.py
├── conftest.py
└── pytest.ini
```

**Decision**: Separate `tests/` directory with unit/integration split

**Rationale**:
- Python convention
- Clear separation between test types
- Easier to run subsets of tests

### Mocking Strategy

#### AI API Mocking
**Decision**: Mock ZhipuAI SDK calls in tests, provide real API tests as optional

**Rationale**:
- Avoid API costs during testing
- Deterministic test results
- Fast execution
- Can still have integration tests with real API (marked as slow/manual)

**Implementation**:
```python
# conftest.py
@pytest.fixture
def mock_zhipuai(monkeypatch):
    class MockResponse:
        async def __aiter__(self):
            yield {"type": "content", "text": "test"}

    mock_client = Mock()
    mock_client.chat.completions.create.return_value = MockResponse()
    monkeypatch.setattr("zhipuai.ZhipuAI", lambda *args: mock_client)
    return mock_client
```

#### Database Mocking
**Decision**: Use in-memory SQLite database for tests

**Rationale**:
- Fast setup and teardown
- Isolated test environment
- Tests actual SQL queries
- No external dependencies

**Implementation**:
```typescript
// test-utils/test-db.ts
export function createTestDatabase() {
  const db = new Database(':memory:');
  runMigrations(db);
  return db;
}
```

#### Frontend API Mocking
**Decision**: Use MSW (Mock Service Worker) for API mocking

**Rationale**:
- Intercepts requests at network level
- Works with any HTTP client
- Can test error scenarios
- Reusable across component tests

### Test Data Management

**Decision**: Use factories/builders for test data generation

**Rationale**:
- Consistent test data
- Easy to create variations
- Self-documenting

**Example**:
```typescript
// test-utils/factories.ts
export function createTestMessage(overrides = {}) {
  return {
    id: crypto.randomUUID(),
    role: 'user',
    content: 'Test message',
    timestamp: new Date(),
    ...overrides,
  };
}
```

### CI/CD Integration

**Decision**: Use GitHub Actions with matrix testing

**Configuration**:
```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        service: [frontend, backend, ai-service]
    steps:
      - uses: actions/checkout@v3
      - name: Run tests
        run: |
          cd ${{ matrix.service }}
          npm test # or python -m pytest
```

**Rationale**:
- Parallel execution across services
- Clear failure attribution
- Scalable as project grows

## Risks / Trade-offs

### Risk: Slow test execution
**Mitigation**:
- Keep unit tests fast (<10s total)
- Use test.only during development
- Implement test timeouts
- Consider test sharding if needed

### Risk: Flaky E2E tests
**Mitigation**:
- Use proper wait strategies (wait for elements, not arbitrary timeouts)
- Reset state between tests
- Run E2E tests less frequently (not on every commit)
- Retry logic for network-dependent tests

### Risk: Maintenance burden
**Mitigation**:
- Focus on testing stable interfaces
- Avoid over-mocking
- Keep tests simple and readable
- Regular test suite reviews

### Trade-off: Test coverage vs. speed
**Decision**: Prioritize critical paths over 100% coverage

**Rationale**:
- 70-80% coverage provides good confidence
- Allows faster iteration
- Focuses effort on high-value tests

## Migration Plan

### Phase 1: Infrastructure Setup (Week 1)
1. Install testing dependencies
2. Configure Jest for frontend/backend
3. Configure pytest for AI service
4. Create test utilities and helpers
5. Set up CI/CD pipeline

### Phase 2: Critical Path Tests (Week 2)
1. Backend API endpoint tests (conversations, chat streaming)
2. Frontend component tests (ChatContainer, MessageBubble)
3. AI provider unit tests (GLM4Provider)
4. Database model tests

### Phase 3: Integration & E2E (Week 3)
1. API integration tests
2. Frontend-backend integration
3. End-to-end user flows
4. Error handling scenarios

### Phase 4: Documentation & Polish (Week 4)
1. Testing guide in README
2. Example tests for common patterns
3. Code review checklist update
4. Developer onboarding updates

### Rollback Plan
If testing infrastructure causes issues:
1. Tests are optional - can be skipped in development
2. CI can be configured to warn instead of fail
3. Individual test files can be disabled
4. Complete removal is straightforward (delete test files, uninstall dependencies)

## Open Questions

1. **Q**: Should we mock the entire Express app or use supertest with real app?
   **A**: Use real app with supertest - tests actual routing and middleware

2. **Q**: How to handle streaming tests (SSE)?
   **A**: Use EventSource polyfill in tests, mock fetch responses

3. **Q**: Should we test React components with shallow rendering or full DOM?
   **A**: Full DOM with Testing Library - better reflects user experience

4. **Q**: How to test Next.js specific features (App Router, Server Components)?
   **A**: Use `@testing-library/react` with Next.js test utilities, focus on integration tests for routing

5. **Q**: Should tests run in parallel?
   **A**: Yes for isolation, use `--runInBand` flag if needed for debugging
