#!/bin/bash
# Test GLM-4.6 API streaming

echo "=========================================="
echo "Testing GLM-4.6 Streaming API"
echo "=========================================="
echo ""

echo "📡 Test 1: Basic Chat (Fast Mode)"
echo "----------------------------------------"
curl -N -X POST http://localhost:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "你好，请用一句话介绍你自己"}
    ],
    "deep_thinking": false
  }'

echo ""
echo ""
echo "=========================================="
echo ""

echo "🧠 Test 2: Deep Thinking Mode"
echo "----------------------------------------"
curl -N -X POST http://localhost:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "什么是人工智能？"}
    ],
    "deep_thinking": true
  }'

echo ""
echo ""
echo "=========================================="
echo "✅ Tests completed!"
