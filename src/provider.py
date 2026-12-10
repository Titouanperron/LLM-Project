"""Account for API responses without logging credentials or request bodies."""
import json
import os
from pathlib import Path
from time import perf_counter

def client(stage, *, max_retries=2, timeout=30):
    if os.getenv("LLM_BACKEND") == "ollama":
        from .ollama_provider import LocalClient
        return LocalClient(stage, timeout, max_retries)
    import httpx
    from openai import OpenAI

    ledger = os.getenv("LLM_USAGE_LEDGER")
    if not ledger:
        return OpenAI(max_retries=max_retries, timeout=timeout)

    def start(request):
        request.extensions["lab_start"] = perf_counter()

    def record(response):
        elapsed = (perf_counter() - response.request.extensions["lab_start"]) * 1000
        request = response.request
        response.read()
        try:
            body = response.json()
        except ValueError:
            body = {}
        usage = body.get("usage") or {}
        error_code = (body.get("error") or {}).get("code")
        if error_code in {"insufficient_quota", "credit_balance_exhausted"}:
            response.headers["x-should-retry"] = "false"
        entry = {
            "stage": stage, "endpoint": request.url.path, "status": response.status_code,
            "error_code": error_code,
            "model": body.get("model"), "usage": usage, "http_ms": round(elapsed, 2),
        }
        with Path(ledger).open("a", encoding="utf-8") as file:
            file.write(json.dumps(entry) + "\n")

    http = httpx.Client(timeout=timeout, event_hooks={"request": [start], "response": [record]})
    return OpenAI(max_retries=max_retries, timeout=timeout, http_client=http)
