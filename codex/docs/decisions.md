# Decision log

**29 December 2026 · Managed runs** — Keep Sol Medium for routine writing and retain independent review. Luna handles recognized mechanical work. Astra handles specialist work with the existing Sol access fallback. Planning remains opt-in. Interactive chats keep their selected model.

Four ai-ded-PR commits with Sol reviewing yielded Luna 1/4 (990,646 tokens), Sol 2/4 (1,294,850), Astra 1/4 (937,347). Long lines used the separate Sol approval retest. All three passed that original fixture, but replay exposed missed CR edge cases. Only Sol also passed heading. No writer was accepted on bullets or large. Five review-only Seatbelt warnings and zero approval errors were recorded. Missing holdouts are unknown. These results cannot establish a cheaper route or justify skipping review.

Interleave matched trials ABBA with equal cache preparation, permissions and checks. Price fresh input, cached input and output separately at workspace rates per million. Divide all costs, including failures, planning, retries and review, by accepted tasks. Report undefined at zero acceptances or missing prices. Keep raw totals visible. Ablate prose rules individually and delete zero-lift additions while preserving safety requirements.

Require 30 distinct matched pairs, ten per risk tier, independent verification and no lost acceptances or escapes. Require at least 10% fewer tokens with preserved quality (slower allowed), or higher acceptance and faster execution with at least one improving by 10% and no token increase. Require a positive lower bound on the gain.

**Original decisions from 26 December, subject to the current gate above.** These are engineering choices for Mohit. Evidence and boundaries are in [research](research.md).

| ID | Decision | Expected benefit | Cost or reconsideration trigger |
|---|---|---|---|
| 01 | Keep global instructions short and load the existing feature skill for larger work. | Avoid repeating entire playbooks. | Global guidance still consumes context. Trim it if routine work starts producing ceremony. |
| 02 | Separate a playbook from an executable check. | The model interprets intent. Code decides whether a defined assertion passed. | A weak assertion can admit bad work. Test a bad fixture and a good control. |
| 03 | Use one writer and at most two concurrent spawned threads by default. | Avoid overlapping edits and duplicated exploration. | For measured independent work, use separate scopes or worktrees. Thread count is a concurrency limit, not a spend cap. |
| 04 | Use an independent reviewer for high-risk edits. | Challenge assumptions around permissions, billing, retries, migrations and partial failures. | More tokens. Require a concrete failure path and evidence. Same-family models can share blind spots. |
| 05 | Keep each confirmed failure in the normal test path plus a small project case. | Future work sees pending evidence early. | Registries can grow. Remove obsolete cases only when the behavior changes or stronger coverage replaces them. |
| 06 | Never execute repo-provided commands in prompt or stop hooks. | Opening an unfamiliar repo cannot trigger arbitrary test execution through this scanner. | The agent has to inspect and run a pending test. Hooks require one-time user trust. |
| 07 | Give the scripted runner two attempts. | Bound model calls and require a new verdict after repair. | Hard cases may stop. Inspect the specific blocker before increasing the budget. |
| 08 | Leave commits, PRs, messages, deployment, account rules and trust decisions alone. | Preserve project ownership and work boundaries. | Deployment checks still need the actual environment and authorization. |
| 09 | Use the installed native CLI in interactive Zsh on Apple Silicon. | Bypass a broken npm launcher without modifying Node or system libraries. | Recheck the path after package upgrades. Other shells may still use broken Node. |
| 10 | Keep local dotfiles as source and a separate engineering record. | Reinstall without exporting private config, tokens or project lists. | Refresh the record when policy changes. No remote sync is implied. |
| 11 | Derive replay selectors from observed named failures. | No classification inference or generated commands from raw shell text. | Coverage is limited to recognized test formats. |
| 12 | Keep automatic cases local and visible on demand. | No worktree noise or new hook approvals. | A new checkout starts without local history. Shared tests remain in the repo. |
| 13 | Avoid forcing a retry for an automatic observation alone. | A diagnostic can stop after reporting a known defect. | Enforce critical checks through CI and the explicit runner. |
| 14 | Turn explicit function examples into native tests using deterministic templates. | No second model and a durable assertion in normal test discovery. | Only simple literal inputs and outputs qualify. Broader requirements need semantic interpretation. |
| 15 | Let the active session write files under its usual permissions. | The host hook cannot silently edit an unrelated checkout. | Delivery depends on the agent carrying out the step. Stop warns when it cannot verify a red-to-green run. |

## Model and cost policy

| Where | Model and effort | Selection |
|---|---|---|
| Local config default | GPT-6.2 Sol, medium | Replaces GPT-6.3 Astra medium for general work. Explicit client choices may win. |
| flow_scout | GPT-6 Luna, low | Narrow lookups with just path and symbol results |
| flow_reviewer | GPT-6.2 Sol, medium | Focused correctness review |
| flow_specialist | GPT-6.3 Astra, medium | Cross-service failure analysis or difficult risk review |
| Scripted start and run | Same three tiers | Risk words win, then short mechanical prompts, then Sol. Run uses Sol review except for the high tier. |

The [OpenAI model guide](https://developers.openai.com/api/docs/guides/model-selection) and [Codex manual](https://developers.openai.com/codex/codex-manual.md) support this division. All three appeared in this machine's model catalog. Account access, pricing and accepted settings can differ. The launcher uses the role model and effort for its writer, without inheriting the role's review instructions. The desktop app does not run this text classifier. It applies its chosen parent model and can delegate according to the instructions. No silent fallback to a more expensive provider.

### How to know whether the policy saves money

Compare matched tasks on the same checkout, fixtures and tool permissions. Include tiny edits, bugs, ordinary features, high-risk changes and read-only questions. Compare prior Astra defaults and current routing. Record input, cached input, output, wall time, tool calls, retries, review findings and final acceptance. Include failed attempts and all child runs. For metered usage apply the actual workspace rates to each bucket, avoiding double-counting cached input. Use credits where that is what the plan reports.

**Cost per accepted task** equals total measured cost across all attempts divided by accepted tasks. Keep failures and escaped regressions visible. A cheap run that generates rework can be more expensive overall. Changes to review or routing require a qualifying comparison. If repeat failures survive, inspect the grader before increasing reasoning effort. No measured savings claim is available yet.
