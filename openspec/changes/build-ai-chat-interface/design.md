# Design: AI Chat Interface

## Context
Building a web-based AI chat application from scratch that requires integration of multiple systems: frontend UI, backend API, real-time streaming, AI service integration, and data persistence. The application needs to provide a DeepSeek-like experience with deep thinking capabilities and smooth streaming responses.

**Constraints:**
- Learning/playground project - prioritize simplicity over production optimization
- Must support real-time streaming for responsive UX
- Need to manage conversation state across multiple sessions
- Must integrate with external AI/LLM APIs

**Stakeholders:**
- End users seeking AI assistance
- Developers learning streaming technologies
- Future maintainers of codebase

## Goals / Non-Goals

**Goals:**
- Create functional AI chat interface with streaming responses
- Implement conversation management (create, view, delete)
- Provide smooth UX with real-time feedback
- Use shadcn UI for consistent, modern design
- Maintain clean architecture for future extensibility
- Support deep thinking mode with visual indicators

**Non-Goals:**
- Production-scale performance optimization
- Multi-user authentication/authorization (single-user initially)
- Advanced AI features (image generation, voice, etc.)
- Mobile native applications
- Real-time collaboration between users
- Message encryption or advanced security

## Decisions

### Decision 1: Monorepo Structure
**Choice:** Use monorepo with separate frontend and backend directories

**Rationale:**
- Aligns with project conventions (full-stack monorepo)
- Simplifies development workflow
- Easier to share types between frontend/backend
- Better suited for learning environment

**Alternatives Considered:**
- Separate repositories: Rejected due to increased complexity and slower iteration
- Single full-stack framework (Next.js API routes): Rejected to maintain clear separation of concerns

### Decision 2: Streaming Technology - Server-Sent Events (SSE)
**Choice:** Use SSE for AI response streaming

**Rationale:**
- Simpler than WebSockets for unidirectional streaming
- Built-in reconnection handling
- HTTP-based, easier to debug
- Sufficient for AI response streaming use case
- Better alignment with most LLM API patterns

**Alternatives Considered:**
- WebSockets: More complex, overkill for unidirectional streaming
- Long polling: Poor UX, inefficient
- HTTP/2 streams: More complex setup

### Decision 3: Database - SQLite
**Choice:** Start with SQLite for data persistence

**Rationale:**
- Zero configuration, file-based
- Sufficient for single-user playground
- Easy migration path to PostgreSQL later
- Supports all required queries
- Familiar SQL interface

**Alternatives Considered:**
- PostgreSQL: Overkill for initial playground scope
- In-memory only: Would lose data on restart
- MongoDB: Unnecessary complexity for simple relational data

### Decision 4: State Management - React Context + Hooks
**Choice:** Use React Context API with custom hooks for state management

**Rationale:**
- Built-in, no external dependencies
- Sufficient for app complexity
- Easier to learn and debug
- Follows modern React patterns

**Alternatives Considered:**
- Redux: Too complex for current scope
- Zustand/Jotai: Additional dependency not needed yet
- Server state only: Would result in poor UX and unnecessary API calls

### Decision 5: AI Service Architecture - Python Microservice
**Choice:** Create separate Python service for AI/LLM integration

**Rationale:**
- Leverages Python's superior AI/ML ecosystem
- Better library support for LLM APIs
- Isolates AI logic from main backend
- Aligns with project tech stack (Python for AI/ML)
- Can leverage existing Python streaming libraries

**Alternatives Considered:**
- Node.js for all services: Limited AI library ecosystem
- Direct frontend-to-AI: Security and API key exposure issues
- Serverless functions: Added complexity for playground project

### Decision 6: UI Component Library - shadcn/ui
**Choice:** Use shadcn/ui as specified by user

**Rationale:**
- User requirement
- Modern, accessible components
- Built on Radix UI primitives
- Customizable with Tailwind CSS
- Copy-paste approach, no bloat
- Good TypeScript support

### Decision 7: Message Storage Schema
**Choice:** Simple relational schema with Conversations and Messages tables

**Schema:**
```
Conversations
- id (UUID, primary key)
- title (string, nullable)
- created_at (timestamp)
- updated_at (timestamp)

Messages
- id (UUID, primary key)
- conversation_id (UUID, foreign key)
- role (enum: 'user' | 'assistant')
- content (text)
- metadata (JSON, nullable)
- created_at (timestamp)
```

**Rationale:**
- Simple, normalized design
- Easy to query chronologically
- Supports metadata for future extensions
- Standard relational pattern

## Risks / Trade-offs

### Risk: AI API Rate Limits
**Mitigation:**
- Implement request queuing
- Display clear user feedback on rate limit status
- Add retry logic with exponential backoff
- Consider local model fallback for future iteration

### Risk: Streaming Connection Reliability
**Mitigation:**
- Implement automatic reconnection for SSE
- Save partial responses periodically
- Provide manual retry mechanism
- Clear error messaging to users

### Risk: Context Window Management
**Mitigation:**
- Start with simple truncation strategy (keep recent N messages)
- Display warning when approaching limits
- Future: Implement smart summarization

### Trade-off: Simplicity vs Features
**Decision:** Prioritize simplicity for initial implementation
- Start with core features only
- Add complexity based on actual needs
- Document extension points for future features

### Trade-off: Real-time Performance vs Code Clarity
**Decision:** Favor code clarity in playground environment
- Acceptable latency for learning project
- Can optimize later with data
- Focus on understandable patterns

## Migration Plan

### Phase 1: Initial Setup
1. Initialize Next.js frontend with shadcn/ui
2. Set up Node.js backend with TypeScript
3. Create Python AI service stub
4. Configure SQLite database

### Phase 2: Core Features
1. Implement conversation CRUD operations
2. Build basic chat UI
3. Integrate AI service with streaming
4. Connect frontend to backend via SSE

### Phase 3: Polish & Enhancement
1. Add message history viewing
2. Implement deep thinking indicators
3. Enhance error handling
4. Add loading states and transitions

### Rollback Strategy
- Git-based rollback for any phase
- Database migrations tracked separately
- Feature flags for new capabilities (if needed)

## Open Questions

1. **Which LLM API should be the primary integration target?**
   - OpenAI GPT-4?
   - Anthropic Claude?
   - Open-source model via Ollama?
   - Decision needed based on user preference and API access

2. **Should conversations have automatic titles/summaries?**
   - Auto-generate from first message?
   - User-editable?
   - Can defer to later iteration

3. **What's the threshold for "deep thinking" mode?**
   - User-selectable toggle?
   - Automatic based on query complexity?
   - Always-on?
   - Need user input

4. **Performance targets?**
   - What's acceptable latency for message display?
   - Max conversation size to support?
   - Can establish baseline and iterate

5. **Deployment environment?**
   - Local development only initially?
   - Plan for cloud deployment?
   - Affects architecture decisions minimally for now
