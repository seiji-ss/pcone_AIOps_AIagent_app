import { Message } from '../types';

const API_URL = process.env.EXPO_PUBLIC_API_URL ?? 'http://localhost:3000';

// ストリーミングなし版（シンプル・安定）
export async function sendChatMessage(messages: Message[]): Promise<string> {
  const payload = messages
    .filter((m) => !m.isLoading)
    .map((m) => ({ role: m.role, content: m.content }));

  const res = await fetch(`${API_URL}/api/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ messages: payload }),
  });

  if (!res.ok) {
    const err = await res.text();
    throw new Error(`Chat API error: ${err}`);
  }

  const data = await res.json();
  return data.content as string;
}
