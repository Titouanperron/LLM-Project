from decimal import Decimal
import unittest

from src.api_cost import totals

class APICostTests(unittest.TestCase):
    def test_usage_formats_and_cached_rates(self):
        ledger = [
            dict(stage="p1", model="gpt-4o-mini-2024-07-18", status=200, usage={
                "prompt_tokens": 2000, "completion_tokens": 50,
                "prompt_tokens_details": {"cached_tokens": 1000},
            }),
            dict(stage="p2", model="gpt-4o-mini", status=200, usage={"input_tokens": 100, "output_tokens": 10}),
            dict(stage="p3", model="text-embedding-3-small", status=200, usage={"prompt_tokens": 500}),
            dict(stage="p3", model=None, status=429, usage={}),
        ]
        rows = {r["stage"]: r for r in totals(ledger)}
        self.assertEqual(rows["p1"]["estimated_usd"], Decimal("0.000255"))
        self.assertEqual(rows["p2"]["estimated_usd"], Decimal("0.000021"))
        self.assertEqual(rows["p3"]["estimated_usd"], Decimal("0.000010"))
        self.assertEqual(rows["p3"]["failed"], 1)

    def test_unpriced_success_is_reported(self):
        ledger = [dict(stage="judge", model="unlisted", status=200, usage={"input_tokens": 1, "output_tokens": 2})]
        self.assertEqual(totals(ledger)[0]["unpriced"], 1)
