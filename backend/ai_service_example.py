"""Illustrative local Ollama call. Active implementation is in apps.ai_assistant.services."""
import ollama

client = ollama.Client(host="http://127.0.0.1:11434")
response = client.chat(
    model="qwen2.5:3b",
    messages=[
        {"role": "system", "content": "You are a concise customer support assistant."},
        {"role": "user", "content": "Summarise this complaint: my order is late."},
    ],
)
print(response.message.content)
