from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
import os
import json
from dotenv import load_dotenv
from src.providers import get_provider

load_dotenv()

app = FastAPI(title="AI Service", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[Message]
    deep_thinking: bool = False
    model: Optional[str] = None


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    provider_name = os.getenv("AI_PROVIDER", "glm4")
    return {
        "status": "ok",
        "service": "ai-service",
        "provider": provider_name
    }


@app.post("/chat/stream")
async def stream_chat(request: ChatRequest):
    """Stream AI responses using configured provider"""

    try:
        # Get configured provider
        provider = get_provider()

        async def generate_stream():
            """Generate SSE stream from provider"""
            try:
                # Convert messages to dict format
                messages = [{"role": msg.role, "content": msg.content} for msg in request.messages]

                # Stream from provider
                async for event in provider.stream_chat(
                    messages=messages,
                    deep_thinking=request.deep_thinking
                ):
                    # Convert event to SSE format
                    yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"

            except Exception as e:
                # Send error event
                error_event = {
                    "type": "error",
                    "text": f"流式传输错误: {str(e)}",
                    "code": "STREAM_ERROR"
                }
                yield f"data: {json.dumps(error_event, ensure_ascii=False)}\n\n"

        return StreamingResponse(
            generate_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",  # Disable nginx buffering
            }
        )

    except ValueError as e:
        # Provider configuration error
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务错误: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    print(f"Starting AI Service on port {port}")
    print(f"Provider: {os.getenv('AI_PROVIDER', 'glm4')}")
    uvicorn.run(app, host="0.0.0.0", port=port)
