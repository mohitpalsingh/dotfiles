# What the public evidence supports

The sources describe particular teams, experiments and personal habits. Private SpaceX AI production infrastructure and employee account configurations were not available. The installed version is an original Codex adaptation. No third-party plugin code was installed.

## Lauren Tan, @poteto

Tan identifies herself and her Grok Bot work at the start of [her recorded talk](https://www.youtube.com/watch?v=NjoZoUm85x0). The [timestamped transcript](https://www.usetranscribe.io/yt/NjoZoUm85x0/ai-agents-code-quality) helped locate the following sections. Her reported pull-request volume is personal testimony. It provides no cost or defect baseline.

* **03:24–04:14 and 08:16–12:18.** Manual tracing led to a reusable control interface. A CLI starts and drives the app, while a maintained feature map connects a user-visible capability to a route, shortcut or interaction. A screenshot of a small UI region becomes actionable if the agent can navigate there. Our equivalent uses existing test commands, watched files and real-surface verification. A registry of tests cannot navigate an arbitrary app. Add a project-specific driver for repeated flows.
* **12:18–18:23.** Evidence of behavior and code quality answer different questions. Keep good local examples, make invalid states hard to represent, add compiler or lint checks, and reserve prose for judgment. An agent can overlook a style guide. A failed build is observable.
* **18:56–21:10.** Tan describes an internal framework called Dune. Its constraints steer generated code toward supported patterns. Her warning about copied workarounds applies directly to how we store examples. We did not infer Dune's implementation.
* **32:33–33:07.** An outer loop can combine reports and telemetry to dispatch work. That requires identity, access and release controls. We kept this local. No Slack ingestion, background watchers or automatic shipping.

### What actually routes the work

I inspected Cursor's [public pstack source](https://github.com/cursor/plugins/tree/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack) at revision `3f7f415a493a0d5d42c8a178469f0146e8e7f6a1`. This is a snapshot, so defaults can change.

| Component | What the source does | Local translation |
|---|---|---|
| [Mode skill](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/poteto-mode/SKILL.md) | A model follows written instructions, selects a playbook, chooses focused tools and assigns roles. | A short global policy plus the existing feature-engineering skill. Ordinary prompts need no mode name. |
| [Feature playbook](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/poteto-mode/playbooks/feature.md) | Trace dependencies, specify the data shape, identify blockers and independent branches, delegate implementation and verify the actual result. Competing solutions are used for open design choices. | Default to one writer. Split independent reads only when the saved context pays for them. Recheck after changes. |
| [Bug playbook](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/poteto-mode/playbooks/bug-fix.md) | Reproduce, eliminate competing causes with evidence and repeat the original trigger after fixing. | Require the same surface. Keep a cheap red-to-green fixture whenever feasible. |
| [Model setup](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/setup-pstack/SKILL.md) | Detect available models, assign a reasoning budget and persist per-role choices. The snapshot supports multi-vendor panels. | Local Codex role files pin model and effort. No external vendor or three-seat panel. |
| [Verification and reflection](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/README.md) | Separate workflows create and maintain verification tools, critique solutions and capture lessons. | Keep each recurring constraint close to the affected code. A real failure gets a durable guard, even on its first occurrence. |

**The skills-versus-binaries question has two answers.** In this source, playbooks provide judgment and sequencing. Executables provide repeatable observations. Our optional runner additionally controls handoffs through process exit codes, a bounded loop and a structured verdict. That particular runner is our design.

## Mitchell Hashimoto, Ghostty and Rex

In [My AI Adoption Journey, step 5](https://mitchellh.com/writing/my-ai-adoption-journey), Hashimoto describes responding to bad agent behavior by improving guidance or giving the agent a programmed way to verify its work. [Ghostty’s actual instructions](https://github.com/ghostty-org/ghostty/blob/main/AGENTS.md) map situations to specific build commands and filtered tests. [Show Me Your Stack](https://tv.apple.com/ca/episode/mitchell-hashimoto-on-ghostty-rex-and-the-work-he-wont-let-ai-touch/umc.cmc.6z0qm44840ap1ou373w22jn1m?showId=umc.cmc.1fxveyifnbedchey8rz2boioa) identifies the Rex interview. I could not establish that he automatically converts every failure into an executable eval. The local receipt mechanism is our addition.

## OpenAI

[Ryan Lopopolo’s account](https://openai.com/index/harness-engineering/) describes a specific repository with a short entry point, structured documentation, automated architectural boundaries, app observability and agent review cycles. We adopted the short entry point and the feedback loop. [Thibault “Tibo” Sottiaux](https://forum.openai.com/public/videos/event-replay-codex-is-for-everyone-why-codex-matters-beyond-code-2026-05-13) describes keeping goals in files at 35:02. That supports durable context. It does not establish his exact model routing. [OpenAI’s skill evaluation guide](https://developers.openai.com/blog/eval-skills) describes checking execution traces and token usage. Use traces to evaluate behavior when the product under test is the agent itself.

## Anthropic

[Harness design for long-running apps](https://www.anthropic.com/research/harness-design-long-running-apps) separates planning, generation and evaluation. A concrete rubric and an evaluator that can use the real interface help counter self-assessment bias. [Demystifying evals](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) distinguishes new capability measurement from continuous regression protection. It recommends deterministic grading where possible. [The multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system) reports about 15 times chat token volume for that research system and notes the cost of tightly coupled coding work. This number is not a multiplier for this setup.

## Google and DeepMind

[Google’s internal migration tooling](https://research.google/blog/accelerating-code-migrations-with-ai/) combines dependency discovery, edit generation, compile and unit checks, bounded repair using failures, and owner review. [DeepMind’s AlphaEvolve](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/) combines cheaper breadth with deeper proposals and executable scoring. That method relies on a meaningful objective. Use it for measurable optimization with correctness constraints. It is poor evidence for spending on many candidates for routine feature edits.
