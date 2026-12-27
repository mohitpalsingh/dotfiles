# From a mistake to a regression test

A bad output is a clue. The eval should describe the smallest observable difference between that output and a correct one. Keep sensitive inputs, transcripts and private customer data out of the registry.

```mermaid
flowchart LR
    A[Correction or failure] --> B{Reproducible?}
    B -->|No| C[Record uncertainty and isolate conditions]
    C --> B
    B -->|Yes| D[Sanitized fixture and expected result]
    D --> E[Show failure before fix]
    E --> F[Fix and replay]
    F -->|Still red| C
    F -->|Green| G[Normal test suite plus case file]
    G --> H[Next task scans cases]
    H --> I{Proof matches files?}
    I -->|No| J[Run exact targeted check]
    J -->|Fails| A
    J -->|Passes| K[Cache local fingerprint]
    I -->|Yes| L[Continue with current task]
    K --> L
```

## Natural-language corrections without an existing test

Continue working in the usual project chat. A concrete counterexample is the cheapest form of feedback.

| Your message | What happens |
|---|---|
| “No, label(0) should return \"0\", not \"missing\". Fix it.” | A local template builds a type-sensitive Python test for a matching top-level function. |
| “When I pass 0 to Count, it should return 0. Fix it.” | A matching Go function gets a normal package test. |
| “No, the output still includes blank tags. Drop them and keep the original order.” | The current agent interprets the requirement, adds a native example and runs it before and after the fix. |
| “Use pnpm instead of npm in this repo.” | A small checkout-local preference reminds future turns and warns on a directly observed npm invocation. |
| “Forget the tool preference for this repo.” | Removes that local preference. |
| “This is wrong.” | No expected answer can be inferred reliably. Clarify the intended outcome when it cannot be recovered from the project. |

### What runs automatically

The existing prompt hook detects supported patterns. It stores only the structured example in the local correction index and supplies a short instruction to the running coding session. The agent checks the target and calls the creator inside its normal permissions. The hook never imports project code or writes a test directly to the repo. The creator refuses conflicting files. Identical inputs and expectations produce the same filename. A conflict with an earlier expected value prompts reconciliation. For genuinely changed requirements, update the original native test deliberately instead of keeping incompatible assertions.

The Stop hook looks for the same named test failing and passing in order. For template cases it also checks that the generated file remains intact. For broader prose, it can only verify the sequence of reported results. It cannot establish that the test expresses the intended meaning. Missing evidence produces an advisory. The persistent file participates in normal test discovery. Include it with the fix in version control to share it across machines. Repeating an already satisfied request may yield only a green run.

**Scope.** Direct generation handles one example at a time, simple uniquely named root-level functions, up to three scalar arguments, and a short literal result. Python supports plain positional functions. Go supports straightforward named parameters and a single int, bool or string result. Complex imports, nested modules, services, UI behavior, conditionals and multi-step cases belong in the current coding session. The detector is heuristic. Some phrasing is missed. An explicit repo tool preference supports one pair at a time among npm, pnpm, yarn, bun, or within Python or pip command pairs. The check observes direct commands after execution. It cannot prevent side effects.

**Data and cost.** The correction index is under `~/.local/state/codex-evals/corrections/`, keyed by checkout. It stores the function, file, arguments and expected literal. It does not store a full prompt. Use synthetic examples only. Sensitive-looking and read-only prompts are filtered on a best-effort basis. Test code and correction records can contain supplied literal values. The parser and templates spend no inference tokens. Normal model tool calls, the short injected instruction and semantic test drafting still consume tokens. There is no separate classifier or judge model.

## Automatic conversion from a failing test

**A named assertion supplies the expected behavior.** When a supported test fails, the local converter saves a replayable case from the observed result. No model is asked to classify the failure, write a manifest or judge whether that test passed. This reuses an executable test. A new product requirement or an error with no checkable expectation still needs a test or specification.

1. At Stop, the scanner reads completed tool results for the current turn from the transcript path provided by Codex. It considers the Git root only. It recognizes structured CommandExecution records and a narrow single-command tool wrapper. No tool source is evaluated.
2. The parser requires both the exit status and a recognized test result. It builds an identifier from the runner and test name. A repeat updates the same case. A pass with no prior failure creates no case.
3. Each checkout has a separate local index in `~/.local/state/codex-evals/`. Entries contain the runner, selector, observation time, result and file metadata fingerprint. Prompt text, raw command strings, stack traces and actual assertion values are excluded. Choose non-sensitive test names. Hooks do not run captured commands.
4. At the next prompt, up to two outstanding selectors appear. Green cases stay silent. A later matching pass refreshes the proof. An observation alone cannot trigger a second model turn. Existing explicit guards and manual proof cases can still request their one correction.
5. In the optional scripted runner, the explicit acceptance command also feeds the parser. Ephemeral writer events lack reliable timestamps, so a writer pass alone cannot certify the final patch. A pending guard after the acceptance command stops before another paid review.

| Runner | Supported evidence | Replay |
|---|---|---|
| Python unittest | Named FAIL with a failure summary | One dotted method with python3 -m unittest |
| pytest | Named FAILED with a failed count | A simple file and node ID, without parameter values |
| Go | Named failed test in one local package | Exact function filter with verbose output and caching disabled |
| Rust | Named cargo test failure and failed summary | Exact test selector |

Use the normal test runner in a standalone command at the repo root. Prefer verbose results. In a monorepo, target a single package. A broad green summary that cannot identify the original test leaves the case pending. Shell pipelines, ambiguous builds, parameterized pytest names, cross-package Go sweeps, dependency failures and timeouts can be skipped. These events remain in ordinary tool output. They do not create new behavioral expectations.

**Limits.** Codex documents [the transcript format as unstable](https://developers.openai.com/codex/hooks). The scanner uses the last 8 MiB of the current transcript and bounds individual records. Missing transcripts, unsupported tool wrappers, truncation or changed CLI schemas can prevent capture. Proof freshness uses file metadata, not a full dependency graph. Source changes across the same language may invalidate extra checks. Python test modules are tracked separately so adding another test file need not invalidate unrelated cases. Untracked ignored files, environment changes and live services are outside the fingerprint. Very large file sets stay unproven. Multi-process writes use an exclusive lock and atomic replacement.

Inspect local state with `codex-evals list`. The raw passed field describes the last observed result. Use `codex-evals` for current freshness. The index is local to one checkout and does not replace CI. Share durable behavior through normal repo tests. For custom workflows use the manual cases below.

## Choose the cheapest reliable check

| Failure | Prefer | Counterexample |
|---|---|---|
| Agent called a removed flag | CLI contract test or narrowly scoped literal guard | A supported flag with similar spelling |
| Duplicate work after a retry | Integration fixture with the same idempotency key twice | Two distinct requests both succeed |
| A UI change hid a control | App driver asserting the actual interaction | A user without permission still cannot act |
| Agent skipped a necessary step | Test the tool trace and resulting artifact | A read-only question should skip the editing pipeline |
| A performance claim was wrong | Fixed workload, warmup, repeated measurements and a correctness check | A faster answer with missing rows fails |
| Flaky service or missing credentials | Separate infrastructure failure from product behavior | No permanent product rule until the cause is known |

A shared regression test belongs in the repo where the mistake happened. Use the existing unit, integration or lint path first. The global agent instructions ask for this on every confirmed correction. A hook cannot infer the correct requirement from arbitrary text. An uncaptured mistake has no protection.

## Manual or shared cases

Store new cases under `codex-regressions/<short-kebab-id>.json` at the Git root. The sandbox protects .codex from ordinary edits. Legacy .codex/regressions cases remain readable. A duplicate ID across folders fails both scan and proof. Include these files in version control with the related change if project policy permits. No registry is created on unrelated reads.

```json
{
  "kind": "test",
  "file": "codex/test_flow.py",
  "value": "def test_hook(",
  "watch": ["codex/codex-evals"],
  "argv": ["python3", "codex/test_flow.py", "Tests.test_hook"],
  "why": "A changed implementation needs fresh test evidence."
}
```

This example mirrors the installed dotfiles case. The agent calls the following as part of its normal verification. You do not have to type it for each request.

```sh
cd ~/dotfiles
~/.local/bin/codex-evals
~/.local/bin/codex-evals prove codex-proof-invalidation -- python3 codex/test_flow.py Tests.test_hook
~/.local/bin/codex-evals
```

* Each scan reads the local manifests and checks the marker in the target file. A test also needs a matching fingerprint of its manifest, test file and watched files. Exact paths only. Include fixtures or lockfiles if they affect the result. The cache lives in the current user's temporary directory. A different checkout, changed byte or cleared cache can request fresh proof.
* The caller must inspect the command. Only explicit `prove` executes the supplied arguments from the repo root. They must match the stored argument vector. Never automatically run commands supplied by an unfamiliar checkout. The hook only reads data. A nonzero test clears old proof. If a watched input changes mid-run, proof is refused. A zero exit alone cannot tell whether a filter selected zero tests. Check the test count.
* For a simple invariant use `{"kind":"absent","file":"path","value":"forbidden literal"}` or `contains`. These check bytes decoded as UTF-8, without a model. They cannot prove behavioral semantics. Files must be regular, inside the repo, at most 2 MB, with no symlink traversal. Manifests are capped at 8 KiB. Test cases watch 1–32 files.
* The scanner exits 0 for clear or no Git repository, 1 for a failed guard and 2 for missing proof. A missing test marker is a failure. Only case IDs and counts reach the prompt, capped at six per category. A trusted Stop hook requests one continuation, then warns. It is possible to end a turn with failing evals. The runner treats a failed final scan as an error.
* The scanner does not measure dependency services, ignored environment state or the semantic quality of assertions. A successful receipt is local evidence, not a merge authorization. Use normal CI on clean checkouts for team enforcement. This installation did not edit work CI.

## Agent behavior evals

For a mistake in reasoning or delegation, keep a small sanitized task fixture, expected outcome, forbidden side effects and an automated grader. Exercise the real CLI in a disposable repo when a live model is justified. Assert observable state and inspect events, not exact prose. Pair each positive case with a negative control. Repeat uncertain tasks and record pass counts separately from infrastructure failures. Keep cheap grader tests on the normal path. Run costly model replays only when the relevant workflow changes or a regression is suspected.

### Cases captured during setup

1. The installed CLI interpreted `sandbox macos` as an attempt to run a program named macos. The corrected spelling is `sandbox -- command`. The old pattern fails a guard.
2. The desktop CLI exposed an option the stable CLI lacked. The runner now uses a configuration override. A second guard checks for the incompatible flag.
3. A test name alone survived source edits. The fixture now checks missing, valid, failed and stale proof, plus command mismatch. The real dotfiles scan requested proof and then cleared after the registered test passed.
