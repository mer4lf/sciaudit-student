import json
import os

from openai import OpenAI


def ask_json(system, user):
    model = os.environ.get("LMSTUDIO_MODEL", "sciaudit-qwen")
    base_url = os.environ.get("LMSTUDIO_BASE_URL", "http://127.0.0.1:1234/v1")
    response = OpenAI(base_url=base_url, api_key="lm-studio").chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system + " Return only a valid JSON object; no markdown."},
            {"role": "user", "content": user},
        ],
        response_format={"type": "text"},
        temperature=0,
        max_tokens=512,
    )
    value = (response.choices[0].message.content or "").strip()
    if value.startswith("```"):
        value = value.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    return json.loads(value), {"backend": "lm_studio", "model": model, "response_id": response.id,
                               "usage": response.usage.model_dump() if response.usage else None}
