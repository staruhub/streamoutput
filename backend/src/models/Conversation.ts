import db from '../db/database';
import { v4 as uuidv4 } from 'uuid';

export interface Conversation {
  id: string;
  title: string | null;
  created_at: string;
  updated_at: string;
}

export interface Message {
  id: string;
  conversation_id: string;
  role: 'user' | 'assistant';
  content: string;
  metadata: string | null;
  created_at: string;
}

export const ConversationModel = {
  create(title?: string): Conversation {
    const id = uuidv4();
    const stmt = db.prepare(
      'INSERT INTO conversations (id, title) VALUES (?, ?)'
    );
    stmt.run(id, title || null);

    const conversation = db.prepare(
      'SELECT * FROM conversations WHERE id = ?'
    ).get(id) as Conversation;

    return conversation;
  },

  findAll(): Conversation[] {
    const stmt = db.prepare(
      'SELECT * FROM conversations ORDER BY updated_at DESC'
    );
    return stmt.all() as Conversation[];
  },

  findById(id: string): Conversation | undefined {
    const stmt = db.prepare('SELECT * FROM conversations WHERE id = ?');
    return stmt.get(id) as Conversation | undefined;
  },

  update(id: string, title: string): boolean {
    const stmt = db.prepare(
      `UPDATE conversations
       SET title = ?, updated_at = datetime('now')
       WHERE id = ?`
    );
    const result = stmt.run(title, id);
    return result.changes > 0;
  },

  delete(id: string): boolean {
    const stmt = db.prepare('DELETE FROM conversations WHERE id = ?');
    const result = stmt.run(id);
    return result.changes > 0;
  },

  touch(id: string): boolean {
    const stmt = db.prepare(
      `UPDATE conversations
       SET updated_at = datetime('now')
       WHERE id = ?`
    );
    const result = stmt.run(id);
    return result.changes > 0;
  }
};

export const MessageModel = {
  create(
    conversationId: string,
    role: 'user' | 'assistant',
    content: string,
    metadata?: object
  ): Message {
    const id = uuidv4();
    const stmt = db.prepare(
      'INSERT INTO messages (id, conversation_id, role, content, metadata) VALUES (?, ?, ?, ?, ?)'
    );
    stmt.run(
      id,
      conversationId,
      role,
      content,
      metadata ? JSON.stringify(metadata) : null
    );

    // Touch conversation to update its timestamp
    ConversationModel.touch(conversationId);

    const message = db.prepare(
      'SELECT * FROM messages WHERE id = ?'
    ).get(id) as Message;

    return message;
  },

  findByConversationId(conversationId: string): Message[] {
    const stmt = db.prepare(
      'SELECT * FROM messages WHERE conversation_id = ? ORDER BY created_at ASC'
    );
    return stmt.all(conversationId) as Message[];
  },

  delete(id: string): boolean {
    const stmt = db.prepare('DELETE FROM messages WHERE id = ?');
    const result = stmt.run(id);
    return result.changes > 0;
  }
};
