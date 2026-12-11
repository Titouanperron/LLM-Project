import unittest
from src.pa1_strategies import (FEW_SHOT_IDS, LABELS, build_prompt, load_clauses, normalize_label, run, with_retry)


class PA1StrategyTests(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize_label(" service_level. "), "SERVICE LEVEL")
        self.assertEqual(normalize_label("Label: TERMINATION"), "TERMINATION")
        self.assertEqual(normalize_label("TERM"), "TERM")
        self.assertEqual(normalize_label("FEES or TERM"), "INVALID")   # ambiguous -> never guessed
        self.assertEqual(normalize_label(""), "INVALID")

    def test_prompts_same_clause_and_label_only(self):
        c = load_clauses()
        for s in ("zero", "few", "reasoning"):
            p = build_prompt(s, "XYZ clause", c)
            self.assertTrue(p.rstrip().endswith("XYZ clause") or p.rstrip().endswith("Label:"))
            self.assertIn("XYZ clause", p)
        self.assertIn("Do NOT write your reasoning", build_prompt("reasoning", "x", c))

    def test_few_shot_examples_from_different_contracts(self):
        by_id = {x["clause_id"]: x for x in load_clauses()}
        self.assertEqual(len({by_id[i]["contract_id"] for i in FEW_SHOT_IDS}), 2)

    def test_mock_run_50_distinct_ids(self):
        log = run("zero", "mock")
        self.assertEqual(log["records"], 50)

    def test_retry_only_transient(self):
        class RateLimitError(Exception): pass
        class AuthenticationError(Exception): pass
        n = {"k": 0}
        def flaky():
            n["k"] += 1
            if n["k"] < 3: raise RateLimitError()
            return "ok"
        self.assertEqual(with_retry(flaky, base=0), ("ok", 2))
        def auth(): raise AuthenticationError()
        with self.assertRaises(AuthenticationError): with_retry(auth, base=0)


if __name__ == "__main__":
    unittest.main()


class ClaudeCLITests(unittest.TestCase):
    def test_claude_cli_parses_json_without_real_call(self):
        import json, subprocess
        from unittest import mock
        from src import pa1_strategies as m
        out = json.dumps({"result": "FEES", "is_error": False, "usage": {"input_tokens": 40, "output_tokens": 2}})
        fake = subprocess.CompletedProcess([], 0, stdout=out, stderr="")
        with mock.patch("shutil.which", return_value="/usr/bin/claude"), mock.patch("subprocess.run", return_value=fake) as run:
            c = m.call_claude_cli("Clause: x", "haiku")
        self.assertEqual((c.text, c.input_tokens, c.output_tokens), ("FEES", 40, 2))
        self.assertIn("-p", run.call_args[0][0])

    def test_claude_cli_error_is_retryable(self):
        from src.pa1_strategies import ClaudeCLIError, is_retryable
        self.assertTrue(is_retryable(ClaudeCLIError("x")))
