# Ten published workflows and your daily routine

These are ten relevant practitioners, selected for evidence and fit. There is no defensible public leaderboard. The comparison distinguishes personal descriptions, team case studies and research systems. It does not infer anyone's private setup.

| Engineer and source | Public practice | Where yours matches | Difference or gap |
|---|---|---|---|
| [Lauren Tan](https://github.com/cursor/plugins/tree/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack) | Route tasks to playbooks, give workers scoped briefs, drive the real app and verify. | Task routing, role files, executable gates and a reusable case map. | Each app still needs a driver. Competing multi-vendor panels are omitted. |
| [Mitchell Hashimoto](https://mitchellh.com/writing/my-ai-adoption-journey) | Turn every observed agent error into better instructions or tools. | The next agent sees failing guards and stale test evidence. | Recognition and creation of a good test still require judgment. |
| [Boris Cherny](https://threadreaderapp.com/thread/2007179832300581177) | Shared corrections, reusable commands, focused subagents and stop-time verification. | Global guidance, project regressions, reusable roles and a Stop check. | Personal hooks were verified locally. No blanket permission grants. |
| [Ryan Lopopolo](https://openai.com/index/harness-engineering/) | Short entry instructions, repo-local knowledge, architectural checks and review cycles. | Lightweight defaults, machine checks and bounded review. | Architecture linting and observability must be implemented per repo. |
| [Thibault Sottiaux](https://forum.openai.com/public/videos/event-replay-codex-is-for-everyone-why-codex-matters-beyond-code-2026-05-13) | Keep goals in accessible files and reuse recurring workflows. | Durable policy, decisions and versionable cases. | No personal email, calendar or unattended tasks. His private engineering config remains unknown. |
| [Prithvi Rajasekaran](https://www.anthropic.com/research/harness-design-long-running-apps) | Split creation and evaluation, give the judge concrete criteria and direct evidence. | Separate writer and review sessions with a structured verdict in run mode. | Ordinary tasks use a lighter path. No universal UI grading rubric. |
| [Alexander Novikov and the DeepMind team](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/) | Evaluate candidate programs against a measured objective. | Explicit acceptance command, checked patch and targeted repair. | Partial overlap. There is no evolution engine or claim about his everyday workflow. |
| [Simon Willison](https://simonwillison.net/guides/agentic-engineering-patterns/red-green-tdd/) | Require a failing test before the fix, then show green. | Red-to-green guidance and mutation replay in the stress test. | No machine enforcement that a new test actually failed before every edit. |
| [Addy Osmani](https://addyosmani.com/blog/ai-coding-workflow/) | Specify the outcome, decompose, select models by task and inspect the result. | Existing feature skill, scoped checks, model routing and final diff review. | Small work skips a standalone specification. |
| [Peter Steinberger](https://steipete.me/posts/just-talk-to-it) | Estimate change scope, use CLI feedback and inspect real behavior. | Single-writer default, narrow context, executable verification and focused retests. | No persistent fleet of parallel agents. |

## What the approaches share

The strongest overlap is a short path from a change to observable feedback. Engineers disagree about how many agents to use and whether tests should come before or after implementation. For a reproducible defect, start red. For exploratory work, settle the intended behavior before freezing a regression. For high-risk edits, add independent judgment after deterministic checks.

## How to work tomorrow

| Say this in a normal Codex thread | Expected path |
|---|---|
| “Where is this field set?” | Read only. Use a scout only if tracing the field requires broad search. |
| “Fix pagination. The last page repeats the final row.” | Reproduce, add a boundary case, patch, run the same query and guard the regression. |
| “Build CSV export. Respect the filters and existing permissions.” | Trace the feature and auth boundary, test successful and denied requests, seek independent review. |
| “That failed again when the retry arrived out of order.” | Preserve the minimal event sequence in a normal test, register the case and prove it catches the failure. |
| “Reduce p95 latency without changing results.” | Fix workload and correctness conditions first, compare repeated measurements and report variance. |

Supply the goal, an example of good behavior and any real constraint. You do not need to name the skill or pick child models. Ask for evidence when a result matters. For a strict scripted run with a known command use the terminal runner. For ordinary local work the regular chat is cheaper by design, with actual savings dependent on task mix.
