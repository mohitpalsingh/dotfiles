# Operations and rollback

**29 December 2026 · Managed runs** — Keep Sol Medium for routine writing and retain independent review. Luna handles recognized mechanical work. Astra handles specialist work with the existing Sol access fallback. Planning remains opt-in. Interactive chats keep their selected model.

Four ai-ded-PR commits with Sol reviewing yielded Luna 1/4 (990,646 tokens), Sol 2/4 (1,294,850), Astra 1/4 (937,347). Long lines used the separate Sol approval retest. All three passed that original fixture, but replay exposed missed CR edge cases. Only Sol also passed heading. No writer was accepted on bullets or large. Five review-only Seatbelt warnings and zero approval errors were recorded. Missing holdouts are unknown. These results cannot establish a cheaper route or justify skipping review.

The managed runner uses ephemeral noninteractive calls (`-a never`), isolated tool HOME, Go and temporary directories, disabled login shells and shell snapshots, omitted skill descriptions and per-server overrides for configured MCPs. The read-only reviewer receives a bounded, sanitized patch and passing test output. A fix requires input, expected result, observed result and an oracle. Concrete invariant or data-loss defects belong in blocking findings. Missing proof stops the run. Only two rounds are allowed. Retry tests must cover every counterexample. The reviewer checks semantic coverage.

For a small dedicated single-package Go repair use `codex-flow run --repair --max-calls 4 --max-attempt-turns 2 --max-tokens 800000 --max-attempt-tokens 400000 "Fix X" -- go test -json -count=1 ./pkg`. The frozen out-of-tree gate requires an existing failing test, matching executed IDs and no skips, build errors or changed tests. Edit existing Go sources. Add retry regressions in new matching test files. They must fail on the prior implementation and pass on the new one. Ordinary trusted commands retain exit-code checks and limited zero-work detection. They do not get frozen proof.

Limits count subprocess calls including planning, fallback and review. Turns mean invocations per attempt, not individual tools. The CLI reports usage after completion. Overruns or missing usage under a token cap stop acceptance and further calls. An in-flight call can overshoot. Add `--rates rates.json` before the goal with model IDs mapped to fresh_input, cached_input and output prices per million. Capture JSON call and total lines locally. No pricing was assumed in the pilot.

## Where the workflow lives

| Location | Purpose |
|---|---|
| `~/dotfiles/codex/` | Source scripts, role TOMLs, guidance, existing feature skill snapshot, tests and documentation |
| `~/dotfiles/.codex/regressions/` | Three legacy cases, still supported |
| `~/.local/state/codex-evals/` | Per-checkout automatic case indexes. Keep these private. |
| `~/dotfiles/codex-regressions/` | Writable registry and installer safety tests |
| `~/dotfiles/bootstrap.sh` | Full bootstrap invokes the installer. Terminal-only and links-only modes skip it. |
| `~/dotfiles/zsh/zshrc.sh` | Loads the native executable helper from codex/shell.zsh |
| `~/.codex/AGENTS.md` | Bounded section for implementation work, preserving previous guidance |
| `~/.codex/config.toml` | Sol medium, two concurrent child threads and two hook definitions. Prior Git AI and Rex integrations remain. |
| `~/.codex/agents/flow_*.toml` | Three model-specific roles. Their read-only behavior is instructional. The runner also requests a read-only filesystem for its review process. |
| `~/.local/bin/codex-flow` and `~/.local/bin/codex-evals` | Symlinks to the dotfiles executables |
| `~/Documents/personal/engineering/codex-workflow/` | Research record and operating guide |

## Local CLI

Use a new Zsh session. The installed macOS npm launcher had a missing llhttp library. The helper uses the native npm binary when present. Homebrew itself was untouched. The scripts require Python 3.11+, Git and Codex. The bundled copy is for this Mac setup.

```sh
codex --version
codex-flow route "fix typo in README"
codex-flow route "add search pagination"
codex-flow route "fix cross-service retry race"
codex-flow start "add search pagination"
```

Route only prints the model and effort. Start opens an interactive session. Normal app requests need neither command. For an explicit two-process gate use a trusted, clean Git root with an existing commit and a meaningful check. An example for a Go project follows.

```sh
codex-flow run "Fix duplicate delivery under concurrent retries" -- go test ./internal/delivery -count=1
```

Run spends model quota, edits the checkout and runs the supplied command inside the Codex sandbox. It requires an actual patch and checks the Git diff, nonignored new files and an unchanged HEAD. Existing ignored files, external services and hidden dependencies are outside its fingerprint. Use a dedicated checkout. The acceptance command should be independent of the proposed implementation. Review tests for weakening. The reviewer gets the packet and read-only access. A blank verdict, invalid JSON, timeout or nonzero agent exit cannot issue a successful check. Timeouts are 20 minutes per agent process and 10 minutes per acceptance command. A pending scan after acceptance now stops for inspection before another model call. Set explicit limits as shown above.

## Restore elsewhere

Use a reviewed copy of the dotfiles repo. For a different approved work home, set CODEX_HOME to its real local directory before running the installer. A separate device needs its own install. No login, trust state, private config, secrets or company source travels in the package.

```sh
cd ~/dotfiles
python3 codex/install.py --check
python3 codex/install.py
python3 codex/test_flow.py -v
~/.local/bin/codex-evals
```

The installer previews changes with --check. It preserves an existing feature skill and refuses an unrecognized agents table or global override. Rerunning applies the specified model defaults again. If the interpreter path changes, inspect the generated hook definitions again. [Codex hook review](https://developers.openai.com/codex/hooks) requires the user to trust new or changed definitions. In the CLI open `/hooks`, inspect both new commands and approve only the intended ones. New threads load current instructions. A selected model, project instructions, account limits or managed policy may take precedence. Cloud tasks and other machines are outside this local install.

## Historical checks on 26 December

* Stable CLI 0.178.0 and desktop binary 0.180.0-alpha.5.1 rendered their prompt inputs locally. Dotfiles included the global workflow and all three role names. Engineering included the workflow and its existing repo instructions.
* Seven offline tests passed. They cover routing, hook responses and proof invalidation, replay of two incompatible commands, patch drift, the retry and review loop, and a repeated installation in an isolated home.
* The real CLI sandbox accepted a no-op. The actual dotfiles case first returned missing proof, then passed its targeted test and scanned clean. The runner's multi-process test substituted simulated model responses and a test command wrapper. A separate [live stress test](validation.md) exercised a real writer and reviewer on a synthetic bug. Work services and production apps were outside the test.
* Both trusted hooks ran in separate fresh CLI sessions. See [validation](validation.md). The client can place trust entries between generated config comments. Reinstallation preserves them. Never delete a marked config range wholesale.
* The source changes are local and uncommitted. No PR, push, unrelated repository cleanup or work account modification was performed.

## Rollback

1. Disable the two added hooks in `/hooks`. Keep existing hooks. Save current edits before restoring anything.
2. Locate the original backup under `~/.dotfiles-backups/codex-flow-20261226-214045-870382/`. Its manifest lists original paths and whether each existed. Compare those private copies to current files locally. Never publish the backup.
3. Remove the codex-flow section from global AGENTS. In config remove only the added agent setting, the two eval hook definitions and their own markers. Preserve any unrelated hook state inside the region. Restore the prior model `gpt-6.3-astra` and medium effort if still appropriate. Preserve later settings and hooks. Remove the three added agent files and the two symlinks only after checking they still belong to this installation.
4. Remove only the Codex installer block in bootstrap.sh and the source line for codex/shell.zsh in zshrc.sh to prevent reinstallation. Both files contained unrelated changes beforehand. Do not reset the whole repo. Retain regression tests that still protect real behavior.
5. Open a new thread. Check local prompt discovery with `codex debug prompt-input ping`. Keep the output private because it includes local guidance.
