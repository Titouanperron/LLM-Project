import os
import unittest
from unittest.mock import patch

import httpx
from pydantic import BaseModel

from src.ollama_provider import LocalClient
from src.provider import client

class LocalClientTests(unittest.TestCase):
    def setUp(self):
        self.api = LocalClient("test", 120, 0)
        self.addCleanup(self.api.http.close)

    def test_backend_does_not_need_key(self):
        with patch.dict(os.environ, {"LLM_BACKEND": "ollama"}, clear=True):
            api = client("test")
            self.addCleanup(api.http.close)
            self.assertIsInstance(api, LocalClient)
            self.assertEqual(api.http.base_url.host, "127.0.0.1")
            with self.assertRaises(ValueError):
                api.chat_create(model="cloud-model", messages=[])

    def test_structured_output_reuses_validation(self):
        class Extraction(BaseModel):
            value: int

        with patch.object(self.api, "request", return_value={
            "model": "qwen2.5:3b", "message": {"content": '{"value": 7}'},
        }) as request:
            parsed = self.api.parse(model="qwen2.5:3b", instructions="Extract", input="7", text_format=Extraction)
            self.assertEqual(parsed.output_parsed.value, 7)
            self.assertEqual(request.call_args.kwargs["format"]["properties"]["value"]["type"], "integer")

    def test_embedding_order_and_usage(self):
        with patch.object(self.api, "request", return_value={"embeddings": [[1, 0], [0, 1]], "prompt_eval_count": 5}):
            embedded = self.api.embed(model="nomic-embed-text", input=["first", "second"])
            self.assertEqual([x.embedding for x in embedded.data], [[1, 0], [0, 1]])
            self.assertEqual(embedded.usage.total_tokens, 5)

    def test_extraction_restart_preserves_completed_rows(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from src import pa2_r1b

        with TemporaryDirectory() as folder, patch.dict(os.environ, {
            "LLM_BACKEND": "ollama", "OPENAI_MODEL": "qwen2.5:3b",
        }), patch.object(pa2_r1b, "OUTPUT", Path(folder)):
            path = Path(folder) / "resume.jsonl"
            def provider(row):
                if row["source_id"].endswith("::FEES"):
                    raise ValueError("Simulated first-run failure")
                return pa2_r1b.fixture_extract(row)
            with patch.object(pa2_r1b, "live_extract", side_effect=provider):
                self.assertEqual(pa2_r1b.process("live", limit=2, destination=path)["errors"], 1)
            with patch.object(pa2_r1b, "live_extract", side_effect=pa2_r1b.fixture_extract) as resumed:
                self.assertEqual(pa2_r1b.process("live", limit=2, destination=path)["ok"], 2)
                self.assertEqual(resumed.call_count, 1)
                self.assertTrue(resumed.call_args.args[0]["source_id"].endswith("::FEES"))

    def test_local_transport_failure_is_reported(self):
        req = httpx.Request("POST", "http://127.0.0.1:11435/api/chat")
        with patch.object(self.api.http, "post", side_effect=httpx.ConnectError("unavailable", request=req)):
            from openai import APIConnectionError
            with self.assertRaises(APIConnectionError):
                self.api.chat_create(model="qwen2.5:3b", messages=[])
