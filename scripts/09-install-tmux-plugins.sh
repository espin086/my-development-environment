#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=./lib.sh
source "$SCRIPT_DIR/lib.sh"

require_macos
ensure_brew_shellenv

if ! have_cmd tmux; then
  echo "tmux is required. Run ./scripts/02-install-base-packages.sh first." >&2
  exit 1
fi

if [[ ! -e "$HOME/.tmux.conf" ]]; then
  echo "$HOME/.tmux.conf is missing. Run ./scripts/08-link-dotfiles.sh first." >&2
  exit 1
fi

TPM_DIR="$HOME/.tmux/plugins/tpm"
mkdir -p "$(dirname "$TPM_DIR")"
git_clone_or_update https://github.com/tmux-plugins/tpm "$TPM_DIR"

# TPM reads the plugin list from ~/.tmux.conf, so this works outside tmux.
log "Installing tmux plugins listed in ~/.tmux.conf..."
"$TPM_DIR/bin/install_plugins"

log "tmux plugins installed."
log "If tmux is already running, reload it with: tmux source-file ~/.tmux.conf"
