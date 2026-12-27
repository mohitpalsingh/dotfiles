# Use npm's native Codex executable even when Homebrew Node cannot start.
if [[ -x /opt/homebrew/lib/node_modules/@openai/codex/node_modules/@openai/codex-darwin-arm64/vendor/aarch64-apple-darwin/bin/codex ]] && (( ! $+functions[codex] && ! $+aliases[codex] )); then
    function codex {
        /opt/homebrew/lib/node_modules/@openai/codex/node_modules/@openai/codex-darwin-arm64/vendor/aarch64-apple-darwin/bin/codex "$@"
    }
fi
