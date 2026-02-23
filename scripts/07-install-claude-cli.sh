#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=./lib.sh
source "$SCRIPT_DIR/lib.sh"

require_macos
ensure_brew_shellenv

if ! have_cmd npm; then
  echo "npm is required. Run ./scripts/02-install-base-packages.sh first." >&2
  exit 1
fi

npm_global_install_or_update @anthropic-ai/claude-code

if have_cmd claude; then
  log "Claude CLI installed: $(claude --version 2>/dev/null || echo 'version command unavailable')"
fi
