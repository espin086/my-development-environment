#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=./lib.sh
source "$SCRIPT_DIR/lib.sh"

require_macos
ensure_brew_shellenv

if ! have_cmd brew; then
  echo "Homebrew is required. Run ./scripts/01-install-homebrew.sh first." >&2
  exit 1
fi

if [[ -d "/Applications/iTerm.app" ]] || brew list --cask iterm2 >/dev/null 2>&1; then
  log "iTerm2 already installed."
else
  log "Installing iTerm2..."
  brew install --cask iterm2
fi

REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
PROFILE_GUID="6F2C1B7E-3A4D-4E8B-9C51-0D7A2E9B4F10"
DYNAMIC_PROFILES_DIR="$HOME/Library/Application Support/iTerm2/DynamicProfiles"

# iTerm2 loads every file in this folder as a profile and picks up changes live.
mkdir -p "$DYNAMIC_PROFILES_DIR"
backup_and_symlink "$REPO_ROOT/iterm2/profile.json" "$DYNAMIC_PROFILES_DIR/dev.json"

# iTerm2 rewrites its preferences on quit, so only set the default while it is closed.
if pgrep -x iTerm2 >/dev/null 2>&1; then
  log "iTerm2 is running. To make \"Dev\" the default profile:"
  log "  Settings > Profiles > Dev > Other Actions > Set as Default"
else
  defaults write com.googlecode.iterm2 "Default Bookmark Guid" -string "$PROFILE_GUID"
  log "Set \"Dev\" as the default iTerm2 profile."
fi

log "iTerm2 configured."
