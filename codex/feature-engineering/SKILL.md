---
name: feature-engineering
description: Apply Mohit's preferences when brainstorming, designing, or implementing a new software feature, architecture change, or substantial feature extension. Use senior staff architecture judgment, existing code and current org guidance, meaningful tests, and a focused PR. Not needed for routine factual questions or small mechanical edits.
---

# Feature engineering

Use this workflow for Mohit's feature work. Scale depth to the problem. Current instructions override these defaults. Do not turn one project's constraints or decisions into rules for every project.

## Establish the outcome and scope

Infer whether the task is brainstorming, design, implementation, or release preparation. Respect plan-only requests. Once implementation is authorized, carry independent work through verification instead of repeatedly asking to continue.

Establish the users, recurring questions or workflows, larger goal, success criteria, and scope. Fill gaps a first-time feature owner may overlook. Ask only for material information that the repo and connected sources cannot supply. Continue independent work while an answer or external dependency is pending.

Read repository instructions, current changes, and existing implementation. Preserve unrelated work. Trace relevant routes through handlers, services, auth, and response shapes. Use established product vocabulary and distinguish similarly named resources and ID namespaces.

## Design at senior staff depth

The architecture should match senior staff expectations in reasoning and operational completeness. Make the smallest coherent design that achieves the goal, explain consequential tradeoffs, and account for ownership and operation. Do not equate architectural depth with more layers or claim formal staff approval.

- Reason from requirements and constraints. Challenge assumptions, including the user's and your earlier advice, when evidence warrants it.
- Consult current org guidance and working precedents through available company connectors. Prefer official SDKs, supported deployment, onboarding, identity, and gateway patterns. Verify current public product capabilities through primary sources when necessary.
- Distinguish mandatory rules from recommendations and inference. Label evidence as a proposal, code, configuration, live test, or owner decision. A documented option is not automatically approved or deployed.
- Compare plausible options briefly and recommend one with the deciding tradeoffs. Minimize total operational complexity, ownership burden, failure propagation, and blast radius. Sidecars and separate services need justification.
- Make component boundaries clear. Identify code modules, processes, pods, external services, and existing backend APIs. Show request and identity flows without inventing services for ordinary function calls.
- Address compatibility, dependency maturity, protocol versions, performance bounds, failure behavior, observability, rollout, and rollback where material. Test uncertain integration mechanics early through a bounded feasibility spike.
- Share implementation across adapters when useful. Avoid duplicated business logic and unnecessary backend model coupling. Prefer compatible, minimal changes; enforce additive-only changes when requested.
- Separate a useful first release from future capabilities. Split read and write releases when writes add substantial authorization or execution risk.
- Record unresolved decisions with the exact owner question, impact, and validation gate. Continue independent work. Reopen settled decisions only with new evidence.

For a substantial design, another engineer should understand the flows, trust boundaries, alternatives, ownership, delivery sequence, and dependencies without the chat. Use diagrams where helpful. Avoid unrelated template ceremony.

## Make identity and authorization explicit

Trace auth at every hop. Gateway authentication does not automatically grant upstream API access. Distinguish local engineer identity from shared automation identity and explain whose permissions apply.

Prefer supported identity SDKs and org-approved secret storage. Address expiry, renewal, cold starts, revocation, and permission scope. Do not default to permanent human tokens or shared admin credentials. Tool restrictions and backend least privilege are separate controls. Keep credentials out of committed tests, logs, docs, and PRs.

Start with local fixtures. Access preprod or prod only within authorized scope. Audit behavior before calling an operation read-only; GET can have side effects. Code preparation does not authorize deployment, permission changes, or sending messages to other people.

## Implement and test actual usage

Follow existing working code and contract evidence before requesting more curls. Turn useful supplied request/response examples into sanitized fixtures. Keep terminology consistent across code, CLI commands, tool schemas, and docs.

Test user-visible semantics and important failures, not just HTTP 200. Select checks appropriate to the change:

- Contract mapping, envelopes, pagination, filters, date windows, time zones, and ID namespaces.
- Missing versus zero counts, failed versus successful tasks, partial results, freshness, latest-per-type selection, and distinct versus total metrics.
- Permission isolation, auth failures, read-only enforcement, bounded requests, cancellation, and shutdown where relevant.
- Contract drift against real environments when authorized. Compare identical queries and distinguish snapshot changes from decoder defects.
- Clean-checkout or clean-export execution so ignored local files do not hide missing dependencies.

For agent-facing features, evaluate the chain from natural-language request to tool or CLI arguments to a supported final answer. Use realistic cases from authorized user workflows and relevant support-channel history. Include ambiguity and unsupported requests. Recorded plans executed against fixtures are contract tests; they do not prove live NLP quality. Use an efficient evaluation model when requested and available. Report exactly what ran.

Provide one pasteable verification command where practical, with concise redacted output. State failures, skips, and unverified evidence. Distinguish implemented coverage from all backend APIs. Broaden testing only when new findings justify it.

## Deliver a focused review

Update requested design destinations and verify the saved content. Separate confirmed decisions from proposals awaiting dependent teams. Write in Mohit's direct style: short sentences, concrete terms, no emojis, promotional language, or claims of formal approval.

Keep PRs cohesive. Include runtime code, meaningful tests and fixtures, dependency files, and necessary build, CI, and deployment configuration. Keep research notes, generated reports, plans, and design docs local by default unless the user requests them in the PR or the repository requires them. Preserve excluded material locally. Do not remove essential non-code assets merely to shrink the diff.

Before updating an authorized PR, inspect its base, full file list, final diff, and checks on the latest head. Lead with the problem and resulting behavior. Include validation, material limits, external activation gates, and design links. Code review readiness does not establish production approval. Choosing an SDK does not mean it has been integrated.

Keep progress updates concise and useful. Finish with the artifact or PR link, what passed, and any material dependency. Do not request confirmation already given in the session.
