#!/usr/bin/env python3
"""Test script for GLM-4.6 chat streaming."""
import asyncio
import json
import os
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

from src.providers.glm4 import GLM4Provider


async def test_chat():
    """Test chat streaming with GLM-4.6."""
    print("=" * 60)
    print("GLM-4.6 Chat Streaming Test")
    print("=" * 60)
    print()

    try:
        # Initialize provider
        print("🔧 Initializing GLM-4.6 provider...")
        provider = GLM4Provider()
        print(f"✅ Provider initialized successfully")
        print(f"   Model: {provider.get_model_name(deep_thinking=False)}")
        print()

        # Test message
        messages = [
            {"role": "user", "content": "你好，请简单介绍一下你自己"}
        ]

        print("💬 Sending message:", messages[0]["content"])
        print("⏳ Streaming response...\n")
        print("-" * 60)

        # Stream response
        async for event in provider.stream_chat(messages=messages, deep_thinking=False):
            event_type = event.get("type")
            text = event.get("text", "")

            if event_type == "content":
                print(text, end="", flush=True)
            elif event_type == "thinking":
                print(f"\n💭 [Thinking]: {text}")
            elif event_type == "done":
                print("\n" + "-" * 60)
                print("✅ Streaming completed")
            elif event_type == "error":
                print(f"\n❌ Error: {text}")
                print(f"   Code: {event.get('code')}")

        print()

    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        print("\n📝 To fix this:")
        print("   1. Visit https://open.bigmodel.cn/")
        print("   2. Register and get your API key")
        print("   3. Edit ai-service/.env file:")
        print("      GLM_API_KEY=your_actual_key_here")
        print()

    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        print()


async def test_deep_thinking():
    """Test deep thinking mode."""
    print("=" * 60)
    print("GLM-4.6 Deep Thinking Test")
    print("=" * 60)
    print()

    try:
        provider = GLM4Provider()
        print(f"🧠 Deep Thinking Model: {provider.get_model_name(deep_thinking=True)}")
        print()

        messages = [
            {"role": "user", "content": "什么是量子纠缠？请深入解释。"}
        ]

        print("💬 Sending message:", messages[0]["content"])
        print("⏳ Streaming response with deep thinking...\n")
        print("-" * 60)

        thinking_parts = []
        content_parts = []

        async for event in provider.stream_chat(messages=messages, deep_thinking=True):
            event_type = event.get("type")
            text = event.get("text", "")

            if event_type == "thinking":
                thinking_parts.append(text)
                print(f"💭 ", end="", flush=True)
            elif event_type == "content":
                content_parts.append(text)
                print(text, end="", flush=True)
            elif event_type == "done":
                print("\n" + "-" * 60)
                print(f"✅ Streaming completed")
                print(f"   Thinking tokens: {len(''.join(thinking_parts))} chars")
                print(f"   Content tokens: {len(''.join(content_parts))} chars")
            elif event_type == "error":
                print(f"\n❌ Error: {text}")

        print()

    except Exception as e:
        print(f"\n❌ Error: {e}\n")


if __name__ == "__main__":
    print("\n🚀 Starting GLM-4.6 Provider Tests\n")

    # Test 1: Basic chat
    asyncio.run(test_chat())
    print()

    # Test 2: Deep thinking (uncomment if you want to test)
    # print("\nPress Enter to test deep thinking mode...")
    # input()
    # asyncio.run(test_deep_thinking())
