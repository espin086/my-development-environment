#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

steps=(
  "01-install-homebrew.sh"
  "02-install-base-packages.sh"
  "03-install-python-cli-tools.sh"
  "04-install-oh-my-zsh.sh"
  "05-install-zsh-plugins.sh"
  "06-install-codex-cli.sh"
  "07-install-claude-cli.sh"
  "08-link-dotfiles.sh"
  "09-install-tmux-plugins.sh"
  "10-install-iterm2.sh"
)

for step in "${steps[@]}"; do
  printf '\n==> Running %s\n' "$step"
  "$SCRIPT_DIR/$step"
done

printf '\nSetup complete. Restart your terminal or run: exec zsh\n'
