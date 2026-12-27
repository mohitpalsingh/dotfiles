# Codex software factory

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

Keep experiments isolated. Compare matched work with fresh local caches and comparable provider cache use. Count cached input, retries and reviewers in total tokens. Require 30 distinct matched pairs with ten per risk tier, independent verification and zero lost acceptances or escapes. Require either 10% fewer tokens with no quality or time regression, or higher acceptance and faster work with at least one improving by 10% and no token increase. The qualifying improvement needs a positive lower bound.

Pstack and compact traces remain experiments. The latest trace comparison used 8.47% fewer tokens over eight pairs, with three cache matches. The full six-role architecture remains experimental. Versioned evidence and decisions are in the engineering repository under `codex-workflow/experiments/`.
