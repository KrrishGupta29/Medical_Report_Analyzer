import requests
from app.config import OLLAMA_URL, MODEL_NAME

def call_llm(prompt: str, max_tokens=200, temperature=0.2):
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "num_predict": max_tokens,
            "temperature": temperature,
            "stop": ["\n```", "\n\n", "]\n"]  
        }
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=90
    )

    response.raise_for_status()
    return response.json()["response"]
