import os

import httpx


def ask_text(system, user):
    model = os.environ.get("LMSTUDIO_MODEL", "qwen3.5-4b-mlx")
    base_url = os.environ.get("LMSTUDIO_BASE_URL", "http://127.0.0.1:1234")
    # Bypass any configured HTTP proxy for localhost LM Studio requests.
    with httpx.Client(timeout=600, trust_env=False) as client:
        response = client.post(
            f"{base_url.rstrip('/')}/v1/chat/completions",
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "temperature": 0,
                "max_tokens": 512,
                "stream": False,
            },
        )
    response.raise_for_status()
    payload = response.json()
    choices = payload.get("choices", [])
    value = choices[0].get("message", {}).get("content", "").strip() if choices else ""
    if not value:
        raise ValueError(f"LM Studio returned no final message. Usage: {payload.get('usage')}")
    return value, {
        "backend": "lm_studio",
        "model": model,
        "response_id": payload.get("id"),
        "usage": payload.get("usage"),
        "raw_output": value,
    }
