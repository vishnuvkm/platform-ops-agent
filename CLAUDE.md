# Platform Ops Agent

An agent that answers questions about an AWS account (resources, costs, alarms) using
read-only tools, then learns from runbooks, gets evaluated, and ships with Terraform.
Built in stages as a learning project; see notes/roadmap.md for the goal and current stage.

## Working rules
- Explain each step before doing it; the owner wants to understand, not just receive code.
- Secrets never enter Git: no keys, account IDs or ARNs in committed files. Use .env (gitignored).
- AWS tools are read-only. Any write action needs explicit human approval.
- Develop and test locally with mocked AWS responses; real AWS is a separate account used at deploy time.
- Python managed with uv. One branch per stage, merged by PR, tagged stage-N.

## Current stage
Stage 1 (LLM basics). Update this line when a stage starts.
Local models via Ollama: qwen3.5:9b for daily development, qwen3.8:27b (18 GB, tight on 24 GB) only for quality comparisons.
Pin and record the Ollama version in every eval run.
