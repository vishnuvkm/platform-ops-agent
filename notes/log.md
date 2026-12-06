# Learning log

A few lines per session: what I tried, what broke, what I learned.

## 2026-12-06
- Read the roadmap; created the platform-ops-agent repo and starter files.
- Learned: AWS has no hard spending cap (budgets and actions lag by hours), so cost safety comes from design: read-only IAM, no always-on resources, destroy after each session.
- Decision: develop and test locally with mocked AWS; deploy to a separate AWS account later.

- Ollama: llama3.1:8b (mid-2024) is old; switched to qwen3:8b, better at tool use and about the same size (5.2 GB). Removed the old model so no unused models pile up.
- Stage 0 done. AWS SSO and budget alert deferred to the separate deploy account.
