# Project Context

## Purpose
ChatStream is a playground project for building a real-time streaming application that combines chat/messaging capabilities with AI interactions. This project serves as an experimental environment for learning and implementing streaming technologies across a full-stack architecture.

## Tech Stack
- **Frontend**: React/Next.js with TypeScript
- **Backend**: Node.js with TypeScript
- **Python Services**: Python for AI/ML integration and data processing
- **Real-time Communication**: WebSockets or Server-Sent Events (SSE) for streaming
- **Type Safety**: TypeScript for JavaScript/Node.js code

## Project Conventions

### Code Style
- Use TypeScript with strict mode enabled
- Follow ESLint and Prettier configurations for consistent formatting
- Use functional components and hooks in React
- Prefer async/await over promise chains
- Use PEP 8 style guide for Python code
- Type all function parameters and return values

### Architecture Patterns
- **Full-stack monorepo or separate services** (to be determined)
- React components follow atomic design principles
- Backend uses modular service-oriented architecture
- Python services handle AI/ML workloads
- Separation of concerns between presentation, business logic, and data layers
- Event-driven architecture for real-time features

### Testing Strategy
- Unit tests for business logic and utilities
- Integration tests for API endpoints
- Component tests for React UI
- Use Jest for JavaScript/TypeScript testing
- Use pytest for Python testing
- Mock external dependencies in tests

### Git Workflow
- Feature branch workflow
- Descriptive commit messages following conventional commits format
- Pull requests for code review
- Keep commits atomic and focused

## Domain Context
- **Streaming**: Real-time data transmission patterns (SSE, WebSockets)
- **Chat Systems**: Message queuing, delivery guarantees, presence indicators
- **AI Integration**: LLM streaming responses, token-by-token rendering
- **State Management**: Handling real-time updates and optimistic UI updates

## Important Constraints
- This is a playground/learning project, not production-ready
- Focus on exploring streaming patterns and technologies
- Performance optimization is secondary to learning and experimentation
- May not follow all production best practices initially

## External Dependencies
- AI/LLM APIs (OpenAI, Anthropic, or similar) for chat capabilities
- WebSocket libraries (Socket.io, ws, or native)
- React and Next.js frameworks
- Node.js runtime environment
- Python runtime and data science libraries
