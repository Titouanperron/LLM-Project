#!/usr/bin/env bash
# Run the supplementary local experiments. Reinvoke the same stage to resume.
set -euo pipefail
cd "$(dirname "$0")"
export LLM_BACKEND=ollama
export LLM_OUTPUT_DIR="$PWD/outputs/ollama"
export LLM_USAGE_LEDGER="$LLM_OUTPUT_DIR/usage.jsonl"
export OPENAI_MODEL=qwen2.5:3b
export EMBED_MODEL=nomic-embed-text
export OPENAI_JUDGE_MODEL=gemma3:1b
unset OPENAI_API_KEY GEMINI_API_KEY GOOGLE_API_KEY
py="${LLM_PYTHON:-.venv/bin/python}"
mkdir -p "$LLM_OUTPUT_DIR"
case "${1:-}" in
  p1|p2|A|B|C|judge) "$py" -m src.ollama_manifest ;;
esac
case "${1:-}" in
  manifest) "$py" -m src.ollama_manifest ;;
  p1-pilot) "$py" -m src.run_pa1 p1 --pilot --output "$LLM_OUTPUT_DIR/p1_pilot" ;;
  p1) "$py" -m src.run_pa1 p1 --output "$LLM_OUTPUT_DIR/p1" ;;
  p2-pilot) "$py" -m src.pa2_r1b --mode live --limit 3 --output "$LLM_OUTPUT_DIR/pa2_pilot.jsonl" ;;
  p2) "$py" -m src.pa2_r1b --mode live --output "$LLM_OUTPUT_DIR/pa2_ollama.jsonl" ;;
  A-pilot|B-pilot|C-pilot) "$py" -m src.rag --variant "${1%-pilot}" --limit 2 ;;
  A|B|C) "$py" -m src.rag --variant "$1" ;;
  lexical) "$py" -m src.pipeline pa3 --mode offline ;;
  evaluate)
    "$py" -m src.pipeline pa4
    "$py" -m src.evidence --input-rate 0 --output-rate 0 --embedding-rate 0
    ;;
  judge-pilot) "$py" -m src.judge --limit 1 ;;
  judge) "$py" -m src.judge ;;
  security) "$py" -m src.live_security ;;
  *) printf 'Use manifest, p1-pilot, p1, p2-pilot, p2, A-pilot, B-pilot, C-pilot, A, B, C, lexical, evaluate, judge-pilot, judge or security.\n'; exit 2 ;;
esac
