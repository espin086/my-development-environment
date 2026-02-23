#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=./lib.sh
source "$SCRIPT_DIR/lib.sh"

require_macos

if [[ ! -d "$HOME/.oh-my-zsh" ]]; then
  echo "Oh My Zsh is required. Run ./scripts/04-install-oh-my-zsh.sh first." >&2
  exit 1
fi

ZSH_CUSTOM_DIR="${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}"
PLUGIN_DIR="$ZSH_CUSTOM_DIR/plugins"
mkdir -p "$PLUGIN_DIR"

git_clone_or_update https://github.com/zsh-users/zsh-autosuggestions "$PLUGIN_DIR/zsh-autosuggestions"
git_clone_or_update https://github.com/zsh-users/zsh-syntax-highlighting.git "$PLUGIN_DIR/zsh-syntax-highlighting"
git_clone_or_update https://github.com/MichaelAquilina/zsh-you-should-use.git "$PLUGIN_DIR/you-should-use"
git_clone_or_update https://github.com/zsh-users/zsh-history-substring-search.git "$PLUGIN_DIR/zsh-history-substring-search"

log "Custom zsh plugins installed."
