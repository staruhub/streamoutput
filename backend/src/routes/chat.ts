import { Router, Request, Response } from 'express';
import fetch from 'node-fetch';

const router = Router();

const AI_SERVICE_URL = process.env.AI_SERVICE_URL || 'http://localhost:8000';

// POST /api/chat/stream - Proxy streaming chat to AI service
router.post('/stream', async (req: Request, res: Response) => {
  try {
    const { messages, deep_thinking, conversation_id } = req.body;

    if (!messages || !Array.isArray(messages)) {
      return res.status(400).json({ error: 'Messages array is required' });
    }

    // Call AI service
    const response = await fetch(`${AI_SERVICE_URL}/chat/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        messages,
        deep_thinking: deep_thinking || false,
      }),
    });

    if (!response.ok) {
      throw new Error(`AI service error: ${response.statusText}`);
    }

    // Set SSE headers
    res.setHeader('Content-Type', 'text/event-stream');
    res.setHeader('Cache-Control', 'no-cache');
    res.setHeader('Connection', 'keep-alive');

    // Pipe the stream from AI service to client
    if (response.body) {
      response.body.pipe(res);
    }

  } catch (error) {
    console.error('Error streaming chat:', error);

    if (!res.headersSent) {
      res.status(500).json({ error: 'Failed to stream chat response' });
    } else {
      // Send error event in SSE format
      res.write(`data: ${JSON.stringify({
        type: 'error',
        text: 'Stream interrupted',
        code: 'STREAM_ERROR'
      })}\n\n`);
      res.end();
    }
  }
});

export default router;
