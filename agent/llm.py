import os
import time

import requests


class LLMError(RuntimeError):
    pass


# Keyless first: Pollinations Classic needs no account and no key.
# Add a free Gemini key (or any other) later and it is used automatically.
CHAT_ENDPOINTS = {
    "pollinations": ("https://text.pollinations.ai/openai", None, "openai-fast"),
    "groq": ("https://api.groq.com/openai/v1/chat/completions", "GROQ_API_KEY", "openai/gpt-oss-120b"),
    "openrouter": ("https://openrouter.ai/api/v1/chat/completions", "OPENROUTER_API_KEY", "openrouter/free"),
    "openai": ("https://api.openai.com/v1/chat/completions", "OPENAI_API_KEY", "gpt-4o-mini"),
}

PROMPT_LIMIT = 15000  # characters; the keyless endpoint caps a prompt at 16,000


def provider():
    return (os.environ.get("LLM_PROVIDER") or "pollinations").strip().lower()


def _model(default):
    return (os.environ.get("LLM_MODEL") or default).strip()


def complete(system, user, max_tokens=1400, temperature=0.4):
    order = [provider()]
    if "pollinations" not in order:
        order.append("pollinations")
    last = None
    for name in order:
        try:
            return _dispatch(name, system, user, max_tokens, temperature)
        except Exception as exc:
            last = exc
            print(f"llm: {name} failed: {exc}")
    raise LLMError(f"all providers failed: {last}")


def _dispatch(name, system, user, max_tokens, temperature):
    if name in CHAT_ENDPOINTS:
        url, key_env, default_model = CHAT_ENDPOINTS[name]
        key = os.environ.get(key_env, "") if key_env else ""
        return _chat(name, url, _model(default_model), key, system, user, max_tokens, temperature)
    if name == "gemini":
        return _gemini(_model("gemini-2.5-flash-lite"), system, user, max_tokens, temperature)
    if name == "anthropic":
        return _anthropic(_model("claude-sonnet-4-5"), system, user, max_tokens, temperature)
    raise LLMError(f"Unknown LLM_PROVIDER: {name}")


def _trim(system, user):
    if len(system) + len(user) <= PROMPT_LIMIT:
        return system, user
    keep = max(0, PROMPT_LIMIT - len(system) - 200)
    return system, user[-keep:]


def _chat(name, url, model, key, system, user, max_tokens, temperature):
    if name != "pollinations" and not key:
        raise LLMError(f"No API key set for provider {name}")
    system, user = _trim(system, user)
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    last = ""
    for attempt in range(3):
        r = requests.post(url, headers=headers, json=body, timeout=180)
        if r.status_code in (402, 429):
            wait = 45
            try:
                wait = int(float(r.headers.get("Retry-After") or 45))
            except ValueError:
                pass
            wait = min(max(wait, 5), 90)
            last = f"{name} {r.status_code}"
            print(f"llm: {name} rate limited, waiting {wait}s")
            time.sleep(wait)
            continue
        if r.status_code >= 400:
            raise LLMError(f"{name} {r.status_code}: {r.text[:300]}")
        data = r.json()
        try:
            return data["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError, TypeError):
            raise LLMError(f"{name} bad response: {str(data)[:300]}")
    raise LLMError(f"{name} still rate limited after retries: {last}")


def _gemini(model, system, user, max_tokens, temperature):
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        raise LLMError("GEMINI_API_KEY is missing")
    system, user = _trim(system, user)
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
        raise LLMError(f"gemini {r.status_code}: {r.text[:300]}")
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
    system, user = _trim(system, user)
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
        raise LLMError(f"anthropic {r.status_code}: {r.text[:300]}")
    data = r.json()
    return "".join(b.get("text", "") for b in data.get("content", []))
