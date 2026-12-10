"""Record and verify the exact local model weights for resumable experiments."""
import json
from pathlib import Path
import platform

import httpx

from .ollama_provider import BASE, MODELS

def main():
    with httpx.Client(base_url=BASE, trust_env=False, timeout=5) as api:
        version = api.get("/api/version")
        version.raise_for_status()
        listing = api.get("/api/tags")
        listing.raise_for_status()
    models = {}
    for entry in listing.json()["models"]:
        name = entry["name"]
        if name == "nomic-embed-text:latest":
            name = "nomic-embed-text"
        if name in MODELS:
            models[name] = {key: entry[key] for key in ("digest", "size", "details")}
    if models.keys() != MODELS:
        raise RuntimeError("The required local model files are not all installed")
    path = Path("outputs/ollama/model_manifest.json")
    if path.exists():
        previous = json.loads(path.read_text())
        if {k: v["digest"] for k, v in previous["models"].items()} != {k: v["digest"] for k, v in models.items()}:
            raise RuntimeError("Local model digests changed. Archive prior results before rerunning.")
    path.write_text(json.dumps({
        "ollama_version": version.json()["version"], "machine": platform.machine(),
        "macos_version": platform.mac_ver()[0], "models": models,
        "endpoint": BASE, "generation_temperature": 0, "generation_context_tokens": 4096,
    }, indent=2, sort_keys=True) + "\n")

if __name__ == "__main__":
    main()
