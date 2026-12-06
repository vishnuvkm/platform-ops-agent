# Agentic Platform Engineering — Learning Roadmap

Dec 5, 2026 · @Vishnu

## Goal and how to use this roadmap

Build one project, a **Platform Ops Agent**, and grow it through six stages until it is a deployed, evaluated, production-style agent platform on AWS. The agent answers questions about an AWS account (resources, costs, alarms) with read-only tools, then learns from runbooks, gets evaluated, and ships with Terraform.

- **Learn by building:** every stage ends with something working in the repo, not a list of tutorials watched.
- **Done when:** each stage has a short checklist; tick it before moving on.
- **Pace:** a suggested 2–3 weeks per stage at 5–6 hours a week; adjust freely.
- **Scope:** agentic platform engineering first; basic ML runs as a lighter parallel track (Stage 6), not an ML-engineer path.

## Repos and local setup

Create three repos under your GitHub account (vishnuvkm). The main project is public so it doubles as a portfolio piece.

| Repo | Visibility | Local path | Holds |
| --- | --- | --- | --- |
| `dotfiles` | Private | `~/Developer/vishnu/dotfiles` | Brewfile, zshrc, gitconfig files, INSTALL-LOG.md |
| `platform-ops-agent` | Public | `~/Developer/vishnu/projects/platform-ops-agent` | The agent, MCP server, RAG, evals, Terraform; `notes/` for stage write-ups |
| `ml-notebooks` | Public | `~/Developer/vishnu/learning/ml-notebooks` | Stage 6 notebooks |

Ground rules for every repo:

- Authenticate with `gh auth login` (HTTPS), using the vishnu Git identity set up in Stage 0.
- Secrets never enter Git: `.env` in `.gitignore`, AWS access through SSO profiles, API keys in the macOS Keychain or a password manager.
- One branch per stage, merged with a short PR description of what was learned; tag the merge `stage-1`, `stage-2` and so on.

## Stage 0 — Setup with Claude Code

Stage 0 builds a tracked, reproducible dev environment, and is your first real Claude Code task.

**Learn**

- Claude Code basics: `CLAUDE.md` project instructions, plan mode, permissions, reviewing diffs before accepting.
- Homebrew with a Brewfile; uv for Python versions and per-project environments.
- Git identities per folder (`includeIf`), `gh` CLI, HTTPS authentication.
- A personal AWS account set up safely: SSO profile, MFA, a budget alert.

**Build**

- The `dotfiles` repo: Brewfile, zshrc, gitconfig-vishnu and gitconfig-sivendu, INSTALL-LOG.md.
- Core tools: uv, awscli, terraform, gh, OrbStack, Ollama, VS Code.

**Done when**

- [x] `brew bundle dump` output is committed and pushed to the private `dotfiles` repo
- [x] A commit in `~/Developer/vishnu` shows your name and email, not Sivendu's
- [ ] Deferred to deploy time (separate AWS account): `aws sts get-caller-identity` works through an SSO profile, and a monthly budget alert is set
- [x] `ollama run qwen3.5:9b` answers a question locally
- [x] `platform-ops-agent` repo exists with a `CLAUDE.md` describing the project

## Stage 1 — LLM basics

Stage 1 turns the API into a small working agent: a CLI that answers questions about your AWS account using three read-only tools.

**Learn**

- The Messages API: system prompts, multi-turn context, streaming.
- Structured output and tool use: tool schemas, the tool-call loop, handling tool errors.
- Tokens, cost and latency: reading usage, prompt caching, choosing a model per task.
- Resources: Anthropic's API docs and the Anthropic courses on GitHub (prompt engineering, tool use).

**Build**

- `ops-agent` CLI in Python with three tools: list resources (EC2, S3), cost by service (Cost Explorer), active CloudWatch alarms.
- Log tokens and cost per run to a local file.

**Done when**

- [ ] It answers five sample questions correctly, such as “what cost the most last month?”
- [ ] Every tool has a unit test with mocked AWS responses
- [ ] The tools' IAM policy is read-only and committed
- [ ] Cost per question is printed after each answer

## Stage 2 — Agents and MCP

Stage 2 moves the tools into an MCP server and wraps them in a proper agent loop with a human approval step for anything that changes state.

**Learn**

- Agent patterns: the tool loop, planning, sub-agents, human-in-the-loop, stopping conditions.
- One framework in depth: Strands Agents (AWS-native) or LangGraph (graph-style control). Pick one; skim the other.
- Model Context Protocol: servers, tools, resources and prompts; stdio vs HTTP transports; auth for remote servers.
- Resources: the MCP docs and SDK examples, and the chosen framework's docs.

**Build**

- `ops-mcp` server exposing the Stage 1 tools.
- The agent rebuilt on the chosen framework, calling tools through MCP.
- One write action (for example, tag an untagged resource) that runs only after you approve it.

**Done when**

- [ ] The MCP server works from Claude Desktop and Claude Code
- [ ] The agent refuses or asks before any write action
- [ ] A short note in `notes/` compares the framework you chose with the one you skimmed

## Stage 3 — RAG

Stage 3 gives the agent knowledge: it answers how-to questions from your own runbooks and notes, and cites the source.

**Learn**

- Embeddings and similarity search; chunking strategies; metadata filters.
- Vector stores: a local one first (Chroma or LanceDB), then a managed one (pgvector or Bedrock Knowledge Bases).
- Hybrid search, reranking, and returning citations.
- When RAG is the wrong tool: live data belongs in tools, not in an index.

**Build**

- An index over a small set of your own runbooks and notes (for example, your TLS/mTLS notes).
- A `search_runbooks` tool the agent calls alongside the AWS tools, answering with source links.

**Done when**

- [ ] A 20-question test set exists, with expected source documents
- [ ] At least 16 of 20 answers cite the right document
- [ ] The agent chooses between live AWS tools and runbook search correctly on mixed questions

## Stage 4 — Evals and observability

Stage 4 is what turns a demo into platform engineering: you can measure whether a change made the agent better or worse, and trace any bad answer to the step that caused it.

**Learn**

- Eval types: tool unit tests, golden question sets, LLM-as-judge with a rubric, trajectory checks (did it call the right tools?).
- Tracing agent runs with OpenTelemetry and an LLM tracing tool (for example Langfuse, self-hosted in OrbStack).
- Guardrails: input and output checks, prompt-injection risks from tool and document content.

**Build**

- An eval suite combining the Stage 1 and Stage 3 question sets, scored automatically.
- A GitHub Actions workflow that runs the evals on every pull request.
- Tracing on every agent run, with token cost per trace.

**Done when**

- [ ] CI fails a pull request when the eval score drops below a set threshold
- [ ] You can open one wrong answer's trace and point to the step that went wrong
- [ ] A prompt-injection test case (a runbook containing hostile instructions) is in the suite and passes

## Stage 5 — Platform on AWS

Stage 5 plays to your strengths: the agent, its MCP server and its index deployed on AWS with Terraform, secured and cost-controlled, and torn down with one command.

**Learn**

- Models on Amazon Bedrock: access, quotas, cross-region inference, cost.
- Bedrock AgentCore: runtime, memory, gateway for tools, identity, observability; compare with a plain Lambda or ECS deployment.
- Security: least-privilege IAM per tool, secrets in Secrets Manager, user auth (Cognito), rate limits.
- Cost controls: budgets, per-request cost tracking, model choice per task.

**Build**

- Terraform for the whole stack: agent runtime, MCP server, vector store, auth, logging.
- A small authenticated API or chat front end in front of the agent.
- An architecture diagram and a cost estimate in the README.

**Done when**

- [ ] `terraform apply` builds everything from an empty account, and `terraform destroy` removes it
- [ ] Only signed-in users can call the agent
- [ ] A month of light use stays inside the budget alert
- [ ] The README explains the architecture well enough to discuss it in an interview

## Stage 6 — Basic ML (parallel track)

Stage 6 gives you enough ML to understand what sits under the APIs, at about one hour a week alongside Stages 1–5.

**Learn**

- The Python data stack: NumPy, pandas, plotting.
- Classic ML with scikit-learn: regression, classification, train/test splits, metrics, overfitting.
- PyTorch basics on the Mac's GPU (the `mps` device): tensors, a small neural network, a training loop.
- How LLMs work at a concept level: tokens, embeddings, transformers, fine-tuning and LoRA.
- Resources: fast.ai Practical Deep Learning for Coders and the Hugging Face courses. Use Google Colab or SageMaker for anything that needs an NVIDIA GPU.

**Build**

- Three notebooks in `ml-notebooks`: a scikit-learn model on your own data (AWS cost history works well), a small PyTorch classifier, and a LoRA fine-tune of a small model on Colab.

**Done when**

- [ ] All three notebooks run end to end and are pushed
- [ ] You can explain, in your own words, why fine-tuning was or wasn't the right choice for the Platform Ops Agent

## Progress tracker and habits

Update the Status column as you go; fill the dates when a stage starts and finishes.

| Stage | Status | Started | Finished | Git tag |
| --- | --- | --- | --- | --- |
| 0 — Setup | Done | 2026-12-05 | 2026-12-06 | `stage-0` |
| 1 — LLM basics | In progress | 2026-12-06 |  | `stage-1` |
| 2 — Agents and MCP | Not started |  |  | `stage-2` |
| 3 — RAG | Not started |  |  | `stage-3` |
| 4 — Evals and observability | Not started |  |  | `stage-4` |
| 5 — Platform on AWS | Not started |  |  | `stage-5` |
| 6 — Basic ML | Not started |  |  | — |

Habits that keep it moving:

- **Fixed slots:** two or three set sessions a week beat one long weekend session.
- **Learning log:** a few lines per session in `notes/log.md` — what you tried, what broke, what you learned.
- **Write up each stage:** a short post (LinkedIn or a blog) when a stage is done; it cements the learning and builds your profile.
- **Spend limits:** an AWS budget alert and a monthly limit on API keys before any code calls a paid model.
- **Tax record:** keep the 4-week usage diary and course or API receipts in `Documents/Family/Admin/Tax/2026-27/`.
