import { Router, Request, Response } from 'express';
import { ConversationModel, MessageModel } from '../models/Conversation';

const router = Router();

// GET /api/conversations - List all conversations
router.get('/', (req: Request, res: Response) => {
  try {
    const conversations = ConversationModel.findAll();
    res.json(conversations);
  } catch (error) {
    console.error('Error fetching conversations:', error);
    res.status(500).json({ error: 'Failed to fetch conversations' });
  }
});

// POST /api/conversations - Create new conversation
router.post('/', (req: Request, res: Response) => {
  try {
    const { title } = req.body;
    const conversation = ConversationModel.create(title);
    res.status(201).json(conversation);
  } catch (error) {
    console.error('Error creating conversation:', error);
    res.status(500).json({ error: 'Failed to create conversation' });
  }
});

// GET /api/conversations/:id - Get single conversation
router.get('/:id', (req: Request, res: Response) => {
  try {
    const { id } = req.params;
    const conversation = ConversationModel.findById(id);

    if (!conversation) {
      return res.status(404).json({ error: 'Conversation not found' });
    }

    res.json(conversation);
  } catch (error) {
    console.error('Error fetching conversation:', error);
    res.status(500).json({ error: 'Failed to fetch conversation' });
  }
});

// DELETE /api/conversations/:id - Delete conversation
router.delete('/:id', (req: Request, res: Response) => {
  try {
    const { id } = req.params;
    const deleted = ConversationModel.delete(id);

    if (!deleted) {
      return res.status(404).json({ error: 'Conversation not found' });
    }

    res.json({ success: true, message: 'Conversation deleted' });
  } catch (error) {
    console.error('Error deleting conversation:', error);
    res.status(500).json({ error: 'Failed to delete conversation' });
  }
});

// GET /api/conversations/:id/messages - Get messages for a conversation
router.get('/:id/messages', (req: Request, res: Response) => {
  try {
    const { id } = req.params;
    const messages = MessageModel.findByConversationId(id);
    res.json(messages);
  } catch (error) {
    console.error('Error fetching messages:', error);
    res.status(500).json({ error: 'Failed to fetch messages' });
  }
});

// POST /api/conversations/:id/messages - Save a message
router.post('/:id/messages', (req: Request, res: Response) => {
  try {
    const { id } = req.params;
    const { role, content, metadata } = req.body;

    if (!role || !content) {
      return res.status(400).json({ error: 'Role and content are required' });
    }

    if (role !== 'user' && role !== 'assistant') {
      return res.status(400).json({ error: 'Role must be user or assistant' });
    }

    const message = MessageModel.create(id, role, content, metadata);
    res.status(201).json(message);
  } catch (error) {
    console.error('Error creating message:', error);
    res.status(500).json({ error: 'Failed to create message' });
  }
});

export default router;
