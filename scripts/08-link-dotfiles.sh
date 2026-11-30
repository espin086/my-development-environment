#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=./lib.sh
source "$SCRIPT_DIR/lib.sh"

require_macos

REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

backup_and_symlink "$REPO_ROOT/zsh/zshrc" "$HOME/.zshrc"
backup_and_symlink "$REPO_ROOT/tmux/tmux.conf" "$HOME/.tmux.conf"

log "Dotfiles linked."
log "Restart your terminal or run: exec zsh"
