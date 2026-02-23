#!/usr/bin/env bash

log() {
  printf '[%s] %s\n' "$(basename "$0")" "$*"
}

have_cmd() {
  command -v "$1" >/dev/null 2>&1
}

require_macos() {
  if [[ "$(uname -s)" != "Darwin" ]]; then
    echo "This setup is intended for macOS (Darwin)." >&2
    exit 1
  fi
}

ensure_brew_shellenv() {
  if [[ -x /opt/homebrew/bin/brew ]]; then
    eval "$(/opt/homebrew/bin/brew shellenv)"
  elif [[ -x /usr/local/bin/brew ]]; then
    eval "$(/usr/local/bin/brew shellenv)"
  fi
}

brew_install_formulae() {
  ensure_brew_shellenv
  for formula in "$@"; do
    if brew list --formula "$formula" >/dev/null 2>&1; then
      log "brew formula already installed: $formula"
    else
      log "Installing brew formula: $formula"
      brew install "$formula"
    fi
  done
}

git_clone_or_update() {
  local repo_url="$1"
  local target_dir="$2"

  if [[ -d "$target_dir/.git" ]]; then
    log "Plugin already present: $target_dir"
    return 0
  fi

  log "Cloning $repo_url -> $target_dir"
  git clone --depth=1 "$repo_url" "$target_dir"
}

pipx_install_or_upgrade() {
  local pkg="$1"
  if pipx list 2>/dev/null | grep -Fq "package ${pkg} "; then
    log "pipx package already installed, upgrading: $pkg"
    pipx upgrade "$pkg" >/dev/null || true
  else
    log "Installing pipx package: $pkg"
    pipx install "$pkg"
  fi
}

npm_global_install_or_update() {
  local pkg="$1"
  if npm list -g --depth=0 "$pkg" >/dev/null 2>&1; then
    log "npm global package already installed, updating: $pkg"
    npm update -g "$pkg" >/dev/null || true
  else
    log "Installing npm global package: $pkg"
    npm install -g "$pkg"
  fi
}

backup_and_symlink() {
  local source_file="$1"
  local target_file="$2"

  if [[ -L "$target_file" ]]; then
    local current_target
    current_target="$(readlink "$target_file")"
    if [[ "$current_target" == "$source_file" ]]; then
      log "Symlink already correct: $target_file -> $source_file"
      return 0
    fi
  fi

  if [[ -e "$target_file" || -L "$target_file" ]]; then
    local backup_path="${target_file}.backup.$(date +%Y%m%d%H%M%S)"
    log "Backing up existing file: $target_file -> $backup_path"
    mv "$target_file" "$backup_path"
  fi

  log "Linking $target_file -> $source_file"
  ln -s "$source_file" "$target_file"
}
