"""Thin client for the local LLM served by Ollama (http://127.0.0.1:11434).

Ollama runs the model on your own machine, so questions never leave the laptop.
Only the standard library is used (no extra dependency).
"""
import json
import urllib.error
import urllib.request

from . import config


class LLMUnavailable(Exception):
    """Ollama is not running, or the model has not been pulled."""


def _post(path, payload, timeout):
    req = urllib.request.Request(config.OLLAMA_URL + path, data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:200]
        raise LLMUnavailable(f"Ollama error {e.code}: {detail}") from e
    except (urllib.error.URLError, ConnectionError, TimeoutError, OSError) as e:
        raise LLMUnavailable(f"Cannot reach Ollama at {config.OLLAMA_URL}: {e}") from e


def is_available():
    """True if Ollama answers and the configured model is installed."""
    try:
        with urllib.request.urlopen(config.OLLAMA_URL + "/api/tags", timeout=3) as resp:
            names = [m["name"] for m in json.loads(resp.read().decode("utf-8")).get("models", [])]
        return config.LLM_MODEL in names or f"{config.LLM_MODEL}:latest" in names
    except Exception:
        return False


def warm_up():
    """Load the model into RAM now (about 45 s on a CPU laptop) so the first real question is not slow.
    Uses the same num_ctx / num_thread as real calls, otherwise Ollama would reload the model."""
    chat([{"role": "user", "content": "Hi"}], max_tokens=1, timeout=180)


def chat(messages, schema=None, temperature=0.1, max_tokens=700, timeout=None):
    """Send a chat to the model and return its reply text.

    schema      a JSON schema -> Ollama forces the reply to match it (reliable structured output)
    temperature low = factual and repeatable, which is what legal answers need
    """
    payload = {
        "model": config.LLM_MODEL,
        "messages": messages,
        "stream": False,
        "keep_alive": config.LLM_KEEP_ALIVE,
        "options": {"temperature": temperature, "num_predict": max_tokens, "num_ctx": 4096},
    }
    if config.LLM_THREADS:
        payload["options"]["num_thread"] = config.LLM_THREADS
    if schema:
        payload["format"] = schema
    if config.LLM_MODEL.startswith(("qwen3", "deepseek-r1")):
        payload["think"] = False          # reasoning models: skip the slow "thinking out loud" phase
    data = _post("/api/chat", payload, timeout or config.LLM_TIMEOUT)
    return data["message"]["content"]
