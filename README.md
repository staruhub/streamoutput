# AI Chat Interface

A full-stack AI chat application with real-time streaming responses and deep thinking capabilities, similar to DeepSeek.

## Project Structure

```
chatStream/
├── frontend/          # Next.js 16 + shadcn/ui frontend
├── backend/           # Node.js + Express + TypeScript API
├── ai-service/        # Python FastAPI AI/LLM service
└── openspec/          # OpenSpec change proposals and specs
```

## Technology Stack

### Frontend
- **Framework:** Next.js 16 (App Router) with TypeScript
- **UI Library:** shadcn/ui with Tailwind CSS
- **State Management:** React Query (@tanstack/react-query)
- **Package Manager:** npm

### Backend
- **Runtime:** Node.js 22+ with TypeScript
- **Framework:** Express 5
- **Database:** SQLite with better-sqlite3
- **API Style:** RESTful with SSE for streaming

### AI Service
- **Framework:** FastAPI (Python 3.13)
- **LLM APIs:** OpenAI & Anthropic SDKs
- **Streaming:** Server-Sent Events (SSE)

## Phase 1 Complete ✓

### 1.1 Frontend Application
- ✓ Next.js 16 with TypeScript initialized
- ✓ shadcn/ui configured with Tailwind CSS
- ✓ Project structure created (components, hooks, lib, types)
- ✓ React Query installed
- ✓ Development server runs successfully on port 3000

### 1.2 Backend API
- ✓ Express + TypeScript server initialized
- ✓ Project structure (routes, controllers, services, models)
- ✓ CORS and error handling middleware configured
- ✓ Health check endpoint: http://localhost:3001/health
- ✓ Development server runs successfully on port 3001

### 1.3 Python AI Service
- ✓ FastAPI service created
- ✓ Virtual environment configured
- ✓ Dependencies installed (FastAPI, OpenAI, Anthropic)
- ✓ Streaming endpoint stub implemented
- ✓ Health check endpoint: http://localhost:8000/health
- ✓ Service runs successfully on port 8000

### 1.4 Database Setup
- ✓ SQLite database configured
- ✓ Migration system implemented
- ✓ Conversations and Messages tables created
- ✓ Database models with CRUD operations
- ✓ Database file: `backend/data/chatstream.db`

## Getting Started

### Prerequisites
- Node.js 22+
- Python 3.13+
- npm 11+

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
# Runs on http://localhost:3000
```

### Backend Setup

```bash
cd backend
npm install
cp .env.example .env
# Edit .env with your configuration
npm run dev
# Runs on http://localhost:3001
```

### AI Service Setup

```bash
cd ai-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your GLM API key from https://open.bigmodel.cn/
# Set GLM_API_KEY=your_actual_key_here
python main.py
# Runs on http://localhost:8000
```

**获取 GLM-4 API Key:**
1. 访问 https://open.bigmodel.cn/
2. 注册/登录账号
3. 进入"API密钥"页面
4. 创建新的 API Key
5. 将 Key 添加到 `.env` 文件的 `GLM_API_KEY` 变量

## Environment Variables

### Backend (.env)
```
PORT=3001
NODE_ENV=development
DATABASE_PATH=./data/chatstream.db
AI_SERVICE_URL=http://localhost:8000
```

### AI Service (.env)
```bash
PORT=8000

# AI Provider (glm4, openai, anthropic)
AI_PROVIDER=glm4

# GLM-4 Configuration (Default)
GLM_API_KEY=your_glm_key_here
GLM_MODEL=glm-4-plus

# Optional: Other providers
# OPENAI_API_KEY=your_key_here
# ANTHROPIC_API_KEY=your_key_here
```

## Database Schema

### Conversations
- `id` (TEXT, PRIMARY KEY)
- `title` (TEXT, NULLABLE)
- `created_at` (TEXT)
- `updated_at` (TEXT)

### Messages
- `id` (TEXT, PRIMARY KEY)
- `conversation_id` (TEXT, FOREIGN KEY)
- `role` (TEXT: 'user' | 'assistant')
- `content` (TEXT)
- `metadata` (TEXT, JSON)
- `created_at` (TEXT)

## Next Steps (Phase 2)

- Implement backend conversation CRUD API endpoints
- Create frontend conversation UI components
- Add conversation state management
- Build message history display

## OpenSpec

This project uses OpenSpec for change management. See `/openspec/changes/build-ai-chat-interface/` for the current change proposal, design decisions, and task tracking.
