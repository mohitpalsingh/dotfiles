# =============================================================================
#                           ZSH Configuration
# =============================================================================

# Discover Homebrew on Apple Silicon and Intel, including non-login shells.
for brew_bin in /opt/homebrew/bin/brew /usr/local/bin/brew; do
    if [[ -x "$brew_bin" ]]; then
        eval "$("$brew_bin" shellenv)"
        break
    fi
done
BREW_PREFIX="${HOMEBREW_PREFIX:-/opt/homebrew}"

# -----------------------------------------------------------------------------
# NVM Configuration (Node Version Manager)
# -----------------------------------------------------------------------------
export NVM_DIR="$HOME/.nvm"
[ -s "${BREW_PREFIX}/opt/nvm/nvm.sh" ] && \. "${BREW_PREFIX}/opt/nvm/nvm.sh"
[ -s "${BREW_PREFIX}/opt/nvm/etc/bash_completion.d/nvm" ] && \. "${BREW_PREFIX}/opt/nvm/etc/bash_completion.d/nvm"

# -----------------------------------------------------------------------------
# PATH Configuration
# -----------------------------------------------------------------------------
export PATH="${BREW_PREFIX}/opt/openjdk/bin:$PATH"  # Java
export PATH="$PATH:$HOME/go/bin"                       # Go
export PATH="$PATH:$HOME/.local/bin"                   # Local binaries (pipx, etc.)
export PATH="$PATH:$HOME/dotfiles/bash"                  # Dotfiles scripts

# -----------------------------------------------------------------------------
# Environment (shared with bash)
# -----------------------------------------------------------------------------
[ -f ~/dotfiles/env/.env ] && . ~/dotfiles/env/.env

# -----------------------------------------------------------------------------
# History Configuration
# -----------------------------------------------------------------------------
HISTFILE=~/.zsh_history
HISTSIZE=50000              # Lines to keep in memory
SAVEHIST=50000              # Lines to save to file
setopt HIST_IGNORE_DUPS     # Don't record duplicate commands
setopt HIST_IGNORE_SPACE    # Don't record commands starting with space
setopt HIST_VERIFY          # Show command before executing from history
setopt SHARE_HISTORY        # Share history between sessions
setopt APPEND_HISTORY       # Append to history file
setopt INC_APPEND_HISTORY   # Add commands immediately

# -----------------------------------------------------------------------------
# Aliases
# -----------------------------------------------------------------------------
alias vi="nvim"
alias vim="nvim"
alias tmux="tmux -2"
alias ll="ls -alF"
alias la="ls -A"
alias l="ls -CF"
alias ..="cd .."
alias ...="cd ../.."
alias grep="grep --color=auto"

# -----------------------------------------------------------------------------
# Directory Navigation
# -----------------------------------------------------------------------------
source ~/dotfiles/zsh/plugins/fixls.zsh
chpwd() ls  # List directory contents on cd

# -----------------------------------------------------------------------------
# Completion System
# -----------------------------------------------------------------------------
autoload -U compinit && compinit
zstyle ':completion:*' menu select
zstyle ':completion:*' matcher-list 'm:{a-zA-Z}={A-Za-z}'  # Case-insensitive completion

# fzf: fuzzy history (Ctrl-R), file finder (Ctrl-T), dir cd (Alt-C)
[ -f "${BREW_PREFIX}/opt/fzf/shell/key-bindings.zsh" ] && source "${BREW_PREFIX}/opt/fzf/shell/key-bindings.zsh"
[ -f "${BREW_PREFIX}/opt/fzf/shell/completion.zsh" ] && source "${BREW_PREFIX}/opt/fzf/shell/completion.zsh"

# -----------------------------------------------------------------------------
# Plugins
# -----------------------------------------------------------------------------
source ~/dotfiles/zsh/plugins/zsh-vi-mode.plugin.zsh
source ~/dotfiles/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh
source ~/dotfiles/zsh/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
source ~/dotfiles/zsh/plugins/zsh-completions/zsh-completions.plugin.zsh
[[ ! -f ~/dotfiles/codex/shell.zsh ]] || source ~/dotfiles/codex/shell.zsh

# -----------------------------------------------------------------------------
# Custom Scripts
# -----------------------------------------------------------------------------
source ~/dotfiles/zsh/keybindings.sh
source ~/dotfiles/zsh/local-llm.sh
source ~/dotfiles/zsh/lockbook.sh
source ~/dotfiles/zsh/prompt.sh

# -----------------------------------------------------------------------------
# Google Cloud SDK
# -----------------------------------------------------------------------------
[ -f "$HOME/google-cloud-sdk/path.zsh.inc" ] && . "$HOME/google-cloud-sdk/path.zsh.inc"
[ -f "$HOME/google-cloud-sdk/completion.zsh.inc" ] && . "$HOME/google-cloud-sdk/completion.zsh.inc"

# Homebrew-installed SDK on a new Mac; old manual installation wins if present.
if [[ ! -d "$HOME/google-cloud-sdk" ]]; then
    [ -f "$BREW_PREFIX/share/google-cloud-sdk/path.zsh.inc" ] && . "$BREW_PREFIX/share/google-cloud-sdk/path.zsh.inc"
    [ -f "$BREW_PREFIX/share/google-cloud-sdk/completion.zsh.inc" ] && . "$BREW_PREFIX/share/google-cloud-sdk/completion.zsh.inc"
fi

# -----------------------------------------------------------------------------
# Perl Configuration (only if perl5 directory exists)
# -----------------------------------------------------------------------------
if [ -d "$HOME/perl5" ]; then
    export PATH="$HOME/perl5/bin${PATH:+:${PATH}}"
    export PERL5LIB="$HOME/perl5/lib/perl5${PERL5LIB:+:${PERL5LIB}}"
    export PERL_LOCAL_LIB_ROOT="$HOME/perl5${PERL_LOCAL_LIB_ROOT:+:${PERL_LOCAL_LIB_ROOT}}"
    export PERL_MB_OPT="--install_base \"$HOME/perl5\""
    export PERL_MM_OPT="INSTALL_BASE=$HOME/perl5"
fi

# Opencode github mcp Oauth
# Secrets are loaded from ~/.zsh_secrets (not committed to git)
[ -f "$HOME/.zsh_secrets" ] && . "$HOME/.zsh_secrets"

# Added by git-ai installer on Tue Sep  8 12:16:16 IST 2026
export PATH="$HOME/.git-ai/bin:$PATH"
