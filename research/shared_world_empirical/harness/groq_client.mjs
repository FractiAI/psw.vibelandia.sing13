/**
 * Minimal Groq OpenAI-compatible chat client (fetch).
 * Reads GROQ_API_KEY from env — never hardcode keys.
 */
const BASE = 'https://api.groq.com/openai/v1';
export const GROQ_MODEL = process.env.GROQ_MODEL || 'openai/gpt-oss-20b';

export function requireGroqKey() {
  const key = process.env.GROQ_API_KEY;
  if (!key) throw new Error('GROQ_API_KEY missing');
  return key;
}

export async function chatCompletion({ messages, tools, temperature = 0, model = GROQ_MODEL }) {
  const key = requireGroqKey();
  const res = await fetch(`${BASE}/chat/completions`, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${key}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      model,
      messages,
      tools: tools?.length ? tools : undefined,
      tool_choice: tools?.length ? 'auto' : undefined,
      temperature,
    }),
  });
  const text = await res.text();
  let data;
  try {
    data = JSON.parse(text);
  } catch {
    throw new Error(`Groq non-JSON ${res.status}: ${text.slice(0, 400)}`);
  }
  if (!res.ok) {
    throw new Error(`Groq ${res.status}: ${data?.error?.message || text.slice(0, 400)}`);
  }
  return data;
}

export function usageOf(data) {
  return {
    promptTokens: data?.usage?.prompt_tokens ?? 0,
    completionTokens: data?.usage?.completion_tokens ?? 0,
    totalTokens: data?.usage?.total_tokens ?? 0,
  };
}
