"""Check access to all configured endpoints using minimal synthetic requests."""
import os
from openai import APIError
from .provider import client

def main():
    api = client("preflight", max_retries=0)
    checks = [
        ("classification", lambda: api.chat.completions.create(
            model=os.environ["OPENAI_MODEL"], messages=[{"role": "user", "content": "Return TERM."}], max_tokens=8)),
        ("extraction", lambda: api.responses.create(
            model=os.environ["OPENAI_MODEL"], input="Return the word TERM.", max_output_tokens=16)),
        ("embedding", lambda: api.embeddings.create(model=os.environ["EMBED_MODEL"], input="Synthetic contract fee")),
        ("judge", lambda: api.chat.completions.create(
            model=os.environ["OPENAI_JUDGE_MODEL"], messages=[{"role": "user", "content": "Return OK."}], max_tokens=8)),
    ]
    failed = False
    for name, check in checks:
        try:
            check()
            print(name, "HTTP 200")
        except APIError as exc:
            failed = True
            print(name, type(exc).__name__, getattr(exc, "status_code", None), getattr(exc, "code", None))
    return int(failed)

if __name__ == "__main__":
    raise SystemExit(main())
