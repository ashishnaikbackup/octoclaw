import os
import requests


class LLMError(RuntimeError):
    pass


CHAT_ENDPOINTS = {
    "groq": (
        "https://api.groq.com/openai/v1/chat/completions",
        "GROQ_API_KEY",
        "openai/gpt-oss-120b",
    ),
    "openrouter": (
        "https://openrouter.ai/api/v1/chat/completions",
        "OPENROUTER_API_KEY",
        "openrouter/free",
    ),
    "openai": (
        "https://api.openai.com/v1/chat/completions",
        "OPENAI_API_KEY",
        "gpt-4o-mini",
    ),
}


def provider():
    return (os.environ.get("LLM_PROVIDER") or "gemini").strip().lower()


def _model(default):
    return (os.environ.get("LLM_MODEL") or default).strip()


def complete(system, user, max_tokens=1500, temperature=0.4):
    p = provider()

    if p in CHAT_ENDPOINTS:
        url, key_env, default_model = CHAT_ENDPOINTS[p]
        return _chat(url, _model(default_model), os.environ.get(key_env, ""), system, user, max_tokens, temperature)

    if p == "gemini":
        return _gemini(_model("gemini-2.5-flash-lite"), system, user, max_tokens, temperature)

    if p == "anthropic":
        return _anthropic(_model("claude-sonnet-4-5"), system, user, max_tokens, temperature)

    raise LLMError(f"Unknown LLM_PROVIDER: {p}")


def _chat(url, model, key, system, user, max_tokens, temperature):
    if not key:
        raise LLMError(f"No API key set for provider {provider()}")
    r = requests.post(
        url,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        },
        timeout=180,
    )
    if r.status_code >= 400:
        raise LLMError(f"{provider()} {r.status_code}: {r.text[:400]}")
    return r.json()["choices"][0]["message"]["content"] or ""


def _gemini(model, system, user, max_tokens, temperature):
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        raise LLMError("GEMINI_API_KEY is missing")
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        params={"key": key},
        json={
            "system_instruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
        },
        timeout=180,
    )
    if r.status_code >= 400:
        raise LLMError(f"gemini {r.status_code}: {r.text[:400]}")
    data = r.json()
    try:
        parts = data["candidates"][0]["content"]["parts"]
    except (KeyError, IndexError):
        raise LLMError("gemini returned no candidates: " + str(data)[:300])
    return "".join(p.get("text", "") for p in parts)


def _anthropic(model, system, user, max_tokens, temperature):
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not key:
        raise LLMError("ANTHROPIC_API_KEY is missing")
    r = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        },
        timeout=180,
    )
    if r.status_code >= 400:
        raise LLMError(f"anthropic {r.status_code}: {r.text[:400]}")
    data = r.json()
    return "".join(b.get("text", "") for b in data.get("content", []))
