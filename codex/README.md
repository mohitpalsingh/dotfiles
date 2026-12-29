# friday · Codex engineering workflow

## Using friday

[Open the animated walkthrough](docs/friday.html) · [Read the design](docs/friday.md)

In Codex App or CLI, describe the desired behavior, an example and what to preserve. Ordinary chats follow your local policy. For a managed run, use a clean, dedicated Git checkout and a trusted check. Review the diff before publishing.

```sh
# Preview and install from your dotfiles checkout
python3 ~/dotfiles/codex/install.py --check
python3 ~/dotfiles/codex/install.py
# Inspect routing and pending checks
~/.local/bin/codex-flow route "Fix long-line parsing"
~/.local/bin/codex-evals
# Example managed repair. Requires an existing failing test. Uses model quota.
~/.local/bin/codex-flow run --repair --max-calls 4 --max-attempt-turns 2 \
  --max-tokens 800000 --max-attempt-tokens 400000 \
  "Fix long-line parsing" -- go test -json -count=1 ./internal/core/diff
```

For ordinary work use `codex-flow run "goal" -- trusted-check args`. A managed run uses one writer and an independent read-only reviewer. `--repair` adds the frozen single-package Go check. Token ceilings are checked when usage arrives. `CHECKED` leaves the patch available for inspection.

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

## Benchmark decision

**29 December 2026 · Managed runs** — Keep Sol Medium for routine writing and retain independent review. Luna handles recognized mechanical work. Astra handles specialist work with the existing Sol access fallback. Planning remains opt-in. Interactive chats keep their selected model.

Four ai-ded-PR commits with Sol reviewing yielded Luna 1/4 (990,646 tokens), Sol 2/4 (1,294,850), Astra 1/4 (937,347). Long lines used the separate Sol approval retest. All three passed that original fixture, but replay exposed missed CR edge cases. Only Sol also passed heading. No writer was accepted on bullets or large. Five review-only Seatbelt warnings and zero approval errors were recorded. Missing holdouts are unknown. These results cannot establish a cheaper route or justify skipping review.

See `~/dotfiles/codex/docs/friday.md` for the current contract and `~/dotfiles/codex/templates/` for repo judgment files.

Use your usual request. Describe the behavior a user should see. Give a counterexample if one matters. Codex should derive a check, preserve unrelated work, make the change and return proof with any remaining gaps.

**Active on this Mac.** Both hooks were approved and verified in fresh CLI sessions. New machines or changed hook definitions may require review in /hooks. See the [live replay](docs/validation.md) for the evidence.

| Read | Purpose |
|---|---|
| [Ten engineers](docs/comparison.md) | How the practices line up and what to ask tomorrow |
| [Stress test](docs/validation.md) | Live results, costs and simulated failures |
| [Field research](docs/research.md) | What Tan, Hashimoto, OpenAI, Anthropic and Google actually published |
| [Failure loop](docs/evals.md) | How to encode a mistake and what the next agent sees |
| [Decisions](docs/decisions.md) | Tradeoffs, model routing, cost and how to measure results |
| [Operations](docs/operations.md) | Setup, checks, evidence, limits and rollback |

## Correct Codex in plain English

Try “No, label(0) should return "0", not "missing". Fix it.” A supported example becomes a repo test. Broader corrections use the existing session to draft a test. [See examples and limits](docs/evals.md).

## Automatic failure capture

A supported named test failure becomes a local replay case at Stop. Repeated failures share one entry. No model call is needed for conversion. A subsequent named pass clears the warning until relevant file metadata changes. [Supported runners and limits](docs/evals.md) cover the exact scope.

## A normal change

```mermaid
flowchart TD
    A[Request] --> B[Scan local regression cases]
    B --> C{Change code?}
    C -->|No| D[Answer with evidence]
    C -->|Yes| E[Inspect scoped rules and existing edits]
    E --> F[Define success and a counterexample]
    F --> G[Reproduce or measure baseline]
    G --> H[One writer changes the smallest coherent unit]
    H --> I[Targeted tests and real surface]
    I -->|Failure| J[Isolate cause and add regression]
    J --> H
    I -->|Pass| K{Risky change?}
    K -->|Yes| L[Independent reviewer if available]
    K -->|No| M[Self-review]
    L --> N{Confirmed issue?}
    M --> N
    N -->|Yes| J
    N -->|No| O[Recheck final diff and pending evals]
    O --> P[Report behavior, proof and gaps]
```

**What is deterministic?** A program chooses the same route for the same text under the same rule version. A guard compares the same inputs. A test can still be flaky. A model can still misunderstand intent. The app follows instructions and trusted hooks. Only the separate runner controls the sequence of processes and exit codes. Neither path guarantees correct software.

## Managed runs · up to two rounds

```mermaid
sequenceDiagram
    participant U as Engineer
    participant R as codex-flow run
    participant W as Writer
    participant G as Local checks
    participant V as Reviewer
    U->>R: Goal and acceptance command
    R->>G: Require clean Git root and scan cases
    loop At most two attempts
        R->>W: Goal, command, previous finding if any
        W-->>R: Working tree patch
        R->>G: Fingerprint, diff check, guards, sandboxed test, guards
        alt Check fails
            G-->>R: Retry with failure notice
        else Stable passing patch
            R->>V: Goal, bounded diff and passing test output
            V-->>R: Oracle findings and separate coverage notes
            R->>G: Compare patch fingerprint again
        end
    end
    R-->>U: CHECKED with fingerprint or nonzero exit
```

The second attempt happens only on an ordinary failed check or a fix verdict. Missing evidence, drift, blocked review or a process error stops the run. The runner leaves local edits for inspection. It never initiates a merge or deploy.

## Example of the intended behavior

“Fix retries creating duplicate notifications.” Start with a fixture that delivers the same event twice and expects a single visible notification. Check a second distinct event still works. Trace the idempotency boundary and try concurrent delivery. A single-thread test alone leaves the race open. A reviewer gets the invariant, changed paths, test command and risk. If a race was missed, keep the minimal failing interleaving in the normal suite and register the test. This example illustrates a design, not a test run on a work service.
