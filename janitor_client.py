import os
import requests
from dotenv import load_dotenv

env_file = os.getenv("ENV_FILE", ".env")
print("Loading env file:", env_file)
load_dotenv(env_file)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
SYSTEM_PROMPT = os.getenv("SYSTEM_PROMPT")
print("FG KEY LOADED:", OPENROUTER_API_KEY)

API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "meta-llama/llama-3-8b-instruct"  # free + good for RP

# Per-channel memory
channel_memory = {}
MAX_MEMORY_LENGTH = 20


def trim_memory(channel_id: int):
    if len(channel_memory[channel_id]) > MAX_MEMORY_LENGTH:
        channel_memory[channel_id] = channel_memory[channel_id][-MAX_MEMORY_LENGTH:]


def get_response(channel_id: int, user_message: str) -> str:
    if channel_id not in channel_memory:
        channel_memory[channel_id] = []

    channel_memory[channel_id].append(
        {"role": "user", "content": user_message})
    trim_memory(channel_id)

    messages = []
    if SYSTEM_PROMPT:
        messages.append({"role": "system", "content": SYSTEM_PROMPT})

    messages.extend(channel_memory[channel_id])

    payload = {
        "model": DEFAULT_MODEL,
        "messages": messages,
        "temperature": 0.8,
        "max_tokens": 300,
    }

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://your-bot-or-github-url.com",
        "X-Title": "GallagherAI Discord Bot"
    }

    try:
        response = requests.post(API_URL, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()

        ai_message = data["choices"][0]["message"]["content"]
        channel_memory[channel_id].append(
            {"role": "assistant", "content": ai_message})

        return ai_message

    except requests.exceptions.HTTPError as e:
        if response.status_code == 429:
            return "OpenRouter rate limit reached. Try again shortly."
        return f"HTTP error: {e}"

    except Exception as e:
        return f"Error contacting OpenRouter: {e}"


print("FG KEY LOADED:", OPENROUTER_API_KEY)
