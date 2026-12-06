# Learning log

A few lines per session: what I tried, what broke, what I learned.

## 2026-12-06
- Read the roadmap; created the platform-ops-agent repo and starter files.
- Learned: AWS has no hard spending cap (budgets and actions lag by hours), so cost safety comes from design: read-only IAM, no always-on resources, destroy after each session.
- Decision: develop and test locally with mocked AWS; deploy to a separate AWS account later.

- Ollama: llama3.1:8b (mid-2024) is old; switched to qwen3:8b, better at tool use and about the same size (5.2 GB). Removed the old model so no unused models pile up.
- Stage 0 done. AWS SSO and budget alert deferred to the separate deploy account.

## 2026-12-06 (later): choosing the local model
- Tested qwen3:8b, qwen3.5:9b and qwen3.8:27b on 6 prompts (arithmetic, JSON-only, two sentences, 3 tool-call cases) at temperature 0.
- qwen3:8b skipped a tool call and used the wrong year; qwen3.5:9b and qwen3.8:27b got every tool case right. Speed: 9B about 30-42 tok/s, 27B about 14-18 tok/s, and the 27B pushed the Mac into swap.
- Decision: qwen3.5:9b for daily work, qwen3.8:27b kept only for quality checks. Removed qwen3:8b.
- Caveat: tiny sample, one run each. Most published tool-calling numbers for the newer models are vendor-reported; the Stage 4 evals should decide.
- Learned: small models can read "on fire" literally; tool descriptions and the system prompt matter.
