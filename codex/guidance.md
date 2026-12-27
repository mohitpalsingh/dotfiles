<!-- codex-flow:start -->
## Default workflow
Apply this policy to every Codex prompt. Match the work to the request. Answer simple questions directly. For software changes, follow the checks below. Use the installed codex-flow run entry point when the user asks for a managed run and a trusted acceptance command is available.

## Software changes
For implementation, inspect local rules and dirty files. Define observable success and a failure case. Reproduce bugs first. Use feature-engineering for substantial design. Keep one writer, small diffs and targeted reads. Run the narrowest relevant checks, exercise the actual surface, then required CI equivalents. Review the final diff including new files. Recheck after edits. Report proof and gaps briefly. Never infer release permission.

Delegate only when allowed and useful. For broad searches use flow_scout. For auth, billing, migrations, concurrency, destructive or cross-service changes, spawn one independent flow_reviewer after checks, or flow_specialist for complex cross-service reasoning. Give the goal, paths, risks and checks, no chat dump. Validate findings, fix and retest. If unavailable, self-review and flag missing independence. No recursive delegation. After two failed attempts change strategy. Keep questions and tiny edits lightweight.

For code edits run ~/.local/bin/codex-evals before and after. For confirmed mistakes add a failing test to the usual suite, fix and rerun. Prefer standalone named checks (unittest -v, pytest -v, go test -v or cargo test). Stop records supported failures and named passes locally. Inspect observed checks before replay. Their status refreshes at Stop. Avoid duplicate manifests. For manual or shared cases use codex-regressions/<id>.json at Git root (legacy .codex/regressions remains readable). Inspect registered argv before running ~/.local/bin/codex-evals prove id -- <matching command>. Never store sensitive data. Report coverage gaps.
<!-- codex-flow:end -->
