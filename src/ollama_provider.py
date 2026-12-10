"""Loopback-only Ollama adapter for the existing lab runners."""
import json
import os
from pathlib import Path
from time import perf_counter, sleep
from types import SimpleNamespace as Record

import httpx
from openai import APIConnectionError, APIStatusError

MODELS = {"qwen2.5:3b", "gemma3:1b", "nomic-embed-text"}
BASE = "http://127.0.0.1:11435"

class LocalClient:
    def __init__(self, stage, timeout, max_retries):
        self.stage = stage
        self.max_retries = max_retries
        self.http = httpx.Client(base_url=BASE, timeout=max(timeout, 120), trust_env=False)
        self.chat = Record(completions=Record(create=self.chat_create))
        self.responses = Record(parse=self.parse)
        self.embeddings = Record(create=self.embed)

    def request(self, route, model, **parameters):
        if model not in MODELS:
            raise ValueError("This runner accepts only the three selected local model tags")
        for attempt in range(self.max_retries + 1):
            started = perf_counter()
            try:
                response = self.http.post(route, json={"model": model, **parameters})
            except httpx.TransportError as exc:
                if attempt < self.max_retries:
                    sleep(2 ** attempt)
                    continue
                raise APIConnectionError(request=exc.request) from exc
            body = response.json()
            ledger = os.getenv("LLM_USAGE_LEDGER")
            if ledger:
                entry = dict(backend="ollama", stage=self.stage, endpoint=route, model=model,
                             status=response.status_code, latency_ms=(perf_counter() - started) * 1000,
                             prompt_tokens=body.get("prompt_eval_count"), output_tokens=body.get("eval_count"),
                             runtime_ns=body.get("total_duration"), external_api_cost_usd=0)
                with Path(ledger).open("a", encoding="utf-8") as file:
                    file.write(json.dumps(entry) + "\n")
            if response.is_success:
                return body
            if response.status_code in {429, 502, 503, 504} and attempt < self.max_retries:
                sleep(2 ** attempt)
                continue
            raise APIStatusError("Local Ollama request failed", response=response, body=None)

    def chat_create(self, *, model, messages, temperature=0, max_tokens=300, response_format=None):
        extra = {}
        if response_format:
            extra["format"] = response_format.get("schema", "json")
        body = self.request("/api/chat", model, messages=messages, stream=False, keep_alive="5m",
                            options=dict(temperature=temperature, num_predict=max_tokens, num_ctx=4096),
                            **extra)
        usage = Record(prompt_tokens=body.get("prompt_eval_count"), completion_tokens=body.get("eval_count"))
        return Record(model=body["model"], choices=[Record(message=Record(content=body["message"]["content"]))],
                      usage=usage, finish_reason=body.get("done_reason"))

    def parse(self, *, model, instructions, input, text_format):
        response = self.chat_create(model=model, messages=[
            {"role": "system", "content": instructions},
            {"role": "user", "content": input},
        ], response_format={"schema": text_format.model_json_schema()}, max_tokens=650)
        return Record(output_parsed=text_format.model_validate_json(response.choices[0].message.content))

    def embed(self, *, model, input):
        body = self.request("/api/embed", model, input=input, truncate=False, keep_alive="5m")
        return Record(data=[Record(index=i, embedding=v) for i, v in enumerate(body["embeddings"])],
                      usage=Record(total_tokens=body.get("prompt_eval_count")))
