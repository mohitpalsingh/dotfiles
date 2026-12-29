# Validation record

**29 December 2026 · Managed runs** — Keep Sol Medium for routine writing and retain independent review. Luna handles recognized mechanical work. Astra handles specialist work with the existing Sol access fallback. Planning remains opt-in. Interactive chats keep their selected model.

Four ai-ded-PR commits with Sol reviewing yielded Luna 1/4 (990,646 tokens), Sol 2/4 (1,294,850), Astra 1/4 (937,347). Long lines used the separate Sol approval retest. All three passed that original fixture, but replay exposed missed CR edge cases. Only Sol also passed heading. No writer was accepted on bullets or large. Five review-only Seatbelt warnings and zero approval errors were recorded. Missing holdouts are unknown. These results cannot establish a cheaper route or justify skipping review.

The historical logs have four fix verdicts and one pass next to warnings with unknown paths. Offline Seatbelt tracing reproduced login-shell Homebrew temporary writes, optional Git index locks and xcrun cache writes. Exact attribution per warning is unavailable. Non-login reads with direct Git and optional locks disabled passed. A negative write remained denied. Unattributed sandbox warnings remain diagnostic. Explicit rejections still stop execution. Historical scores are unchanged.

## Historical validation · 26 December 2026

| Check | Outcome |
|---|---|
| Global discovery | The installed npm CLI rendered all three custom roles and global guidance. The desktop CLI rendered the global policy alongside the engineering repo's own rules. |
| Installer | Dry run after installation listed zero changes. Isolated home test preserved unrelated config. Shell syntax and scoped Git whitespace checks passed. |
| Functional suite | Seven test methods passed. They cover routing, dirty roots, changed patches, hook continuation limits, command drift, stale proof, retry limits and reinstall. |
| Live pair | Sol medium writer and separate Sol medium reviewer completed a synthetic whitespace bug in one pass. No work repo or production deployment was involved. |
| Load | 64 scans × 300 literal cases with 8 concurrent processes. Median 200.5 ms, nearest-rank p95 250 ms, maximum 263 ms in the first local run. All 19,200 case checks passed. |
| Failure burst | With 300 simultaneous failures, both prompt and stop summaries stayed under 550 characters on the fixture. |
| Routing consistency | 10,000 repeated classifications of four fixed examples matched their expected tier. This measures repeatability on those strings, not general language understanding. |
| Simulated reviewer failures | Changed patch, blank evidence, invalid JSON, blocked review, unknown verdict, timeout and repeated fix requests all stopped without success. |
| Hook trust | Both hook entries had saved trust records and both ran on this Mac. The CLI warned that hooks came from two files. The existing Rex and Git AI integrations were left in place. |

## New tests from ordinary corrections

The first clean project contained only an implementation. The prompt “When I pass 0 to rate, it should return 0” produced a new unittest. Codex initially combined a test-file read with the failing command. The test ran, but the observer skipped that compound command. A regression now covers this specific read prefix while continuing to reject arbitrary shell chains.

In a second fresh project the user described blank tags, ordering and duplicates without naming the function or requesting tests. The current model added a normal unittest, observed the failure and passed it after fixing the parser. In a third project the local template turned a numeric input and string expectation into a test that checks both type and value. The original function failed. The corrected function passed.

I restored the original bug. A fresh session received the generated test selector without the original example, reproduced the regression and fixed the implementation. The test file stayed byte-for-byte identical. The recorder initially missed the successful chained unittest runs. A new test covers the exact pattern and rejects nonzero, skipped or mixed shell commands. Replaying the actual event log through the corrected parser produced the failed and passing observations in order.

Ten correction tests, seven capture tests and seven workflow tests passed. The correction suite generated and executed Python and Go examples against intentionally wrong and corrected implementations. It also checked collisions, contradictory expectations, ambiguous targets, opt-outs, direct tool preferences, checkout isolation and 64 simultaneous duplicate submissions. Parsing 10,000 variations of a single supported sentence took 0.036 seconds on a local run. This measures parser throughput, not accuracy on arbitrary conversation. The full fixture run also repeated 19,200 existing scanner checks.

## Automatic conversion stress test

A fresh read-only CLI session ran a failing unittest in a disposable repository. It made no repo changes. The first trial exposed a second tool result format. After adding that parser, the Stop hook saved the exact failed test. A fresh repair session received the selector, fixed the bug and passed it. After deliberately restoring the bug, another read-only session updated the same case. The final clean run received the old selector without it appearing in the user prompt, executed it and cleared the warning. Neither final diagnostic required a continuation.

| Test | Result |
|---|---|
| Real runner outputs | unittest, pytest, Go and Rust each failed and passed a targeted replay on a temporary local project. The live Codex session used unittest. |
| Duplicate burst | 10,000 synthetic failures reduced to 500 cases in 0.146 seconds on one local run. |
| Concurrent updates | 64 distinct updates across eight concurrent workers retained all 64 cases. |
| Negative controls | Missing dependencies, zero tests, skipped cases, malformed results, unsupported commands, older events and a different turn did not certify the test. |
| Existing scanner | 64 runs of 300 cases, eight concurrent processes. The maximum was 239 ms on this run. |
| Test suites | Seven capture methods including real runners, and seven existing workflow methods passed. |

Run the offline checks with `python3 codex/test_capture.py`. Set `CODEX_CAPTURE_LIVE=1` to include the optional native toolchain test with pytest, Go and Cargo installed. Conversion uses no model tokens. Actual coding sessions, any injected reminders and test execution still have costs.

## Fresh-session replay after approval

Each task used a fresh Codex CLI thread. No hook was called by hand in this experiment. No eval command or case name was in the implementation prompts. The normal instructions led the agent to run the test commands.

| Stage | Observed evidence |
|---|---|
| Load test | The prompt event supplied the count and six sample IDs for 300 failed guards. The first response missed the count. Stop triggered one continuation and the corrected response reported 300 and the first ID. This verifies delivery while exposing a model miss. |
| First attempt | A plain correction about zero values produced a failing test and a fix. The sandbox rejected registration inside .codex. This exposed a real installation problem. |
| New registry | A new session started with the original buggy function. It observed two failing assertions, wrote a case in codex-regressions, fixed the function, proved the targeted test and finished with a clear scan. |
| Recurrence | I changed the source so zero was again treated as missing. A separate session received only a request to customize the text for None. UserPromptSubmit supplied the pending case before tool use. The agent reproduced the failure before editing, fixed it, exercised the new option and refreshed the evidence. |
| Clean control | The next read-only session received no pending cases and completed in one response without a Stop continuation. |

The hook checks file fingerprints. The agent decides when and how to run a behavioral test. A stale receipt means a retest is due. It does not prove the behavior is broken. The Stop continuation is limited to one. A blocked or inattentive agent can leave a task incomplete.

The installed suite also passed seven tests and 64 stress scans at eight-way concurrency, each scanning 300 cases. The slowest scan took 286 ms. The agent first verified a temporary checkout. Stop detected that the real dotfiles checkout still lacked proof. The agent then reran the three registered tests from the real root and the scanner returned zero.

The installer now preserves trust state moved inside generated comments and rejects incomplete markers. Duplicate case IDs are excluded from proof. The corresponding tests failed before each change and passed afterward.

## The live experiment

An isolated Python function lowercased a string but retained outside spaces. The initial test failed. The writer changed one line, the sandboxed unit check passed, and the actual reviewer returned pass with a specific coverage gap. The patch fingerprint stayed stable. The reviewer noted that repeated internal spaces were untested.

I added a second test to the disposable fixture, registered it and observed exit 2 for missing evidence. After proving the test, the scan returned 0. I then intentionally collapsed internal spaces. The changed source invalidated proof and the new test failed. Restoring the correct implementation and retesting cleared the scan. The suite therefore detected an actual recurrence of the missed scenario.

| Live process | Input | Cached input included | Output |
|---|---:|---:|---:|
| Writer | 99,980 | 92,900 | 566 |
| Reviewer | 47,693 | 30,986 | 383 |
| Total | 147,673 | 123,886 | 949 |

There were 23,787 uncached input tokens. The reviewer accounted for 16,707 of them. This one small example shows why spawning an independent process for every typo can be expensive. It cannot establish the cheapest model, a percentage saved or a dollar figure. Cached input can still be billed. These are CLI event totals for the live pair only.

## Boundaries

The command line reported nonfatal warnings about shell snapshot capture, some skill icons and an unrelated MCP startup. The fixture required none of those integrations. Noninteractive execution cannot ask a human for approval in the tested configuration. A blocked tool can require a normal interactive thread. No end-to-end Luna or Astra model call, large real service, managed work profile or production CI was tested. Latency depends on repo contents and disk load. Worktrees with many large watched files may exceed the five-second hook timeout.

To repeat offline from dotfiles run `python3 codex/test_flow.py -v` then `python3 codex/stress.py`. The stress program creates a temporary Git repo, loads the current runner and simulates faults without a model. For a live run, use a throwaway checkout and a known acceptance test. It consumes quota.
