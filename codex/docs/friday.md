# friday · Software factory

[Animated walkthrough](friday.html)

### Add repo judgment

From the target repo root, install missing skills without overwriting existing guidance.

```sh
mkdir -p .agents/skills
for skill in design-principles project-goals empirical-research; do
  if [ ! -e ".agents/skills/$skill" ]; then
    cp -R "$HOME/dotfiles/codex/templates/.agents/skills/$skill" .agents/skills/
  fi
done
```

Tailor each `SKILL.md` to the repo. Use `$design-principles` for boundaries, `$project-goals` for priorities and `$empirical-research` for falsifiable comparisons. Open a fresh session in the repo. Codex discovers the entries automatically and can load the bodies when relevant. Keep executable checks in CI.

## Entry points and execution

```mermaid
flowchart TD
    A[Codex App or CLI prompt] --> B[Global AGENTS.md and repository instructions]
    B --> C[UserPromptSubmit hook]
    C --> D{What does the request need?}
    D -->|Answer| E[Direct response]
    D -->|Change code| F[Inspect scope, replay pending checks, define success]
    F --> G[One writer]
    G --> H[Focused tests and repository gates]
    H --> I{Independent review when required}
    I -->|Actionable issue| G
    I -->|Verified| E
    E --> J[Stop hook records named test observations]
    J --> K[Local replay registry]
    K --> C
```

Both local surfaces load the managed policy in the active Codex home's global AGENTS.md. Repository rules add context. The policy scales the work to the request. The two eval hooks provide the automatic parts of the loop. For explicit managed runs, use `codex-flow run "TASK" COMMAND ...` from a clean Git root. This program routes the task, launches a single ephemeral writer, checks the diff and acceptance command, runs the regression gate and sends the patch to an independent read-only reviewer. It fingerprints the patch around checks and review. It allows two writer attempts. Ordinary chats follow the policy with the tools available to the session. [AGENTS.md loading rules](https://learn.chatgpt.com/docs/agent-configuration/agents-md)

| Responsibility | Implementation |
|---|---|
| Coordinator | Global policy and deterministic routing in the local runner |
| Research | Luna Low scout for focused code discovery |
| Builder | Sol Medium for routine managed work, Astra Medium for higher-risk work |
| Verifier | Fresh Sol or Astra session on managed runs, with an explicit verdict and evidence |
| Design and unattended orchestration | Separate, task-specific work. No standing design or night-shift agents are installed. |

## How model selection works

Ordinary App and CLI chats use their selected main model. That model can delegate when authorized. The installed managed runner uses deterministic rules. It routes short, recognized mechanical requests such as typo fixes and file listings to Luna Low. Routine code repairs go to Sol Medium, even when the final patch changes a single line. Risk keywords select Astra Medium. Sol reviews both the Luna and Sol routes. Astra reviews the specialist route. Terra has no installed routing role.

## Managed checks

The managed runner uses ephemeral noninteractive calls (`-a never`), isolated tool HOME, Go and temporary directories, disabled login shells and shell snapshots, omitted skill descriptions and per-server overrides for configured MCPs. The read-only reviewer receives a bounded, sanitized patch and passing test output. A fix requires input, expected result, observed result and an oracle. Concrete invariant or data-loss defects belong in blocking findings. Missing proof stops the run. Only two rounds are allowed. Retry tests must cover every counterexample. The reviewer checks semantic coverage.

For a small dedicated single-package Go repair use `codex-flow run --repair --max-calls 4 --max-attempt-turns 2 --max-tokens 800000 --max-attempt-tokens 400000 "Fix X" -- go test -json -count=1 ./pkg`. The frozen out-of-tree gate requires an existing failing test, matching executed IDs and no skips, build errors or changed tests. Edit existing Go sources. Add retry regressions in new matching test files. They must fail on the prior implementation and pass on the new one. Ordinary trusted commands retain exit-code checks and limited zero-work detection. They do not get frozen proof.

Limits count subprocess calls including planning, fallback and review. Turns mean invocations per attempt, not individual tools. The CLI reports usage after completion. Overruns or missing usage under a token cap stop acceptance and further calls. An in-flight call can overshoot. Add `--rates rates.json` before the goal with model IDs mapped to fresh_input, cached_input and output prices per million. Capture JSON call and total lines locally. No pricing was assumed in the pilot.

## Planner-led runs · opt in

In the App or CLI, ask “Use a planner-led run to fix X. Verify with Y.” From a clean dedicated Git root you can also run `~/.local/bin/codex-flow planned "Fix X" -- python3 -m unittest test_x`. Substitute the real project check. The command runs in the workspace sandbox. Inspect the test and its dependencies first.

1. Recognized mechanical edits skip planning and start on Luna. Otherwise a read-only Astra planner returns scope, a brief and one failure case. Invalid or blocked plans stop before writing.
2. One writer gets the original goal, check and short plan. Bounded work uses Luna, routine work Sol and complex work Astra. Existing risk keywords force Astra. Only model settings come from the role files. The writer gets workspace access.
3. Run diff, acceptance, regression and patch stability checks. A fresh Sol reviewer checks Luna and Sol work. Astra reviews Astra work. A failed acceptance, whitespace error or fix verdict permits one retry at the next tier, capped at Astra. A blocked verdict stops. Inspect remaining edits on failure. No automatic commit.
4. A disposable Python repair passed live with patch fingerprint `ed1829fdc866a762e4519c08824358492b9bc04f7ebe6afccdf192b695981417`. This confirms execution only. The planner may add cost. Compare total planning, writing, retry and review tokens before changing defaults. Ordinary chats keep their selected model.

### Enterprise access and pilot decision

For managed runs, an explicit Astra model-access rejection before work starts permits one Sol retry with the same task, permissions and output schema. The interactive launcher uses Sol if the complete account catalog omits Astra and includes Sol. Native specialist review uses the same brief with the Sol reviewer when Astra is unavailable. Other roles retain their settings. The launcher cannot switch an already-running main chat.

The 28 December pilot stayed opt-in. All three repairs passed in both arms. Planning added 86,043 tokens. Total tokens rose 4.40% and time rose 17.37% in the raw pilot. No pair qualified under the cache rule.

## Regression lifecycle

A supported named test failure creates or refreshes a local observation. The registry retains the selector and state. A qualifying named pass records proof tied to relevant file metadata. Source changes can invalidate that proof and request a retest. A clear correction with a supported literal example can produce a native regression test. Ambiguous cases require a test written against an agreed expectation. Shared tests and manifest entries belong in the affected repository. Prefer a narrow failing check, prove it passes after the repair, and run the existing suite.

The tracker can miss some dependencies, including dynamically imported helpers. Run the native suite when a change crosses that boundary. The prototype dependency observer failed nested-import, subprocess and data-file controls. That experiment remains on hold.

## Dotfiles and trust

| Location | Purpose |
|---|---|
| `dotfiles/codex/` | Canonical policy, installer, hook runner, launcher, roles and tests |
| `~/.local/bin/codex-flow` and `codex-evals` | Symlinks to source-controlled executables |
| `~/.codex/agents/flow_*.toml` | Symlinks to the role definitions |
| `~/.codex/skills/feature-engineering/` | Managed skill files with custom files preserved |
| `~/.codex/AGENTS.md` and `config.toml` | Managed blocks in user-owned files, preserving local settings and hook trust |
| `~/.local/state/codex-evals/` | Local observations. Credentials, settings outside managed blocks and machine state stay local. |

Run `python3 ~/dotfiles/codex/install.py --check` to preview, then run without `--check` to apply. The installer supports a separate local `CODEX_HOME`. Use that installer for each distinct local profile and approve hooks when Codex requests it. Existing sessions can retain startup configuration until restarted. Remote Cloud environments require separate configuration.

## Promotion gate

Keep experiments isolated. Compare matched work with fresh local caches and comparable provider cache use. Interleave matched trials ABBA with equal cache preparation, permissions and checks. Price fresh input, cached input and output separately at workspace rates per million. Divide all costs, including failures, planning, retries and review, by accepted tasks. Report undefined at zero acceptances or missing prices. Keep raw totals visible. Ablate prose rules individually and delete zero-lift additions while preserving safety requirements. Require 30 distinct matched pairs with ten per risk tier, independent verification and zero lost acceptances or escapes. Require either 10% fewer tokens with preserved quality, allowing slower execution, or higher acceptance and faster work with at least one improving by 10% and no token increase. The qualifying improvement needs a positive lower bound.

Pstack and compact traces remain experiments. The latest trace comparison used 8.47% fewer tokens over eight pairs, with three cache matches. The full six-role architecture remains experimental. Versioned evidence and decisions are in the engineering repository under `codex-workflow/experiments/`.

## ai-ded-PR verification

**29 December 2026 · Managed runs** — Keep Sol Medium for routine writing and retain independent review. Luna handles recognized mechanical work. Astra handles specialist work with the existing Sol access fallback. Planning remains opt-in. Interactive chats keep their selected model.

Four ai-ded-PR commits with Sol reviewing yielded Luna 1/4 (990,646 tokens), Sol 2/4 (1,294,850), Astra 1/4 (937,347). Long lines used the separate Sol approval retest. All three passed that original fixture, but replay exposed missed CR edge cases. Only Sol also passed heading. No writer was accepted on bullets or large. Five review-only Seatbelt warnings and zero approval errors were recorded. Missing holdouts are unknown. These results cannot establish a cheaper route or justify skipping review.

The historical logs have four fix verdicts and one pass next to warnings with unknown paths. Offline Seatbelt tracing reproduced login-shell Homebrew temporary writes, optional Git index locks and xcrun cache writes. Exact attribution per warning is unavailable. Non-login reads with direct Git and optional locks disabled passed. A negative write remained denied. Unattributed sandbox warnings remain diagnostic. Explicit rejections still stop execution. Historical scores are unchanged.

Run `./scripts/verify --race` for the parser boundary, payload invariants and worker cancellation. The evidence file is `outputs/verified/four-commit-scores.jsonl`.
