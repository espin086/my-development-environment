# My Development Environment

Shell, tmux and iTerm2 configuration, plus a repeatable macOS bootstrap with a terminal UI
that shows what is installed and installs what is missing.

![The devenv terminal UI](docs/assets/tui-dark.svg)

## Layout

```
zsh/zshrc          Oh My Zsh config, linked to ~/.zshrc
tmux/tmux.conf     tmux config, linked to ~/.tmux.conf
iterm2/profile.json iTerm2 "Dev" profile, linked into iTerm2's DynamicProfiles folder
scripts/           Numbered macOS setup scripts and shared helpers (lib.sh)
devenv             Launcher for the terminal UI and CLI (installs uv if needed)
src/devenv/        Python package: pure core, system layer, CLI and terminal UI
tests/             Unit, CLI, headless UI and architecture tests
```

## Quick start

```bash
./devenv
```

This opens the terminal UI. It needs nothing installed first: the launcher fetches
[uv](https://docs.astral.sh/uv/) if it is missing, and uv brings its own Python.

To install everything without the UI, run `./devenv install --all` or the plain
script `./scripts/setup-macos.sh`. Then restart your terminal (or run `exec zsh`).

## Terminal UI

The screen lists the ten components with their state: installed, incomplete (some parts
missing) or missing. Each line says what is absent.

| Key | Button | Action |
| --- | --- | --- |
| `Ctrl+N` | Install next | Install the first missing component, in install order |
| `Ctrl+S` | Install selected | Install the highlighted component |
| `Ctrl+A` | Install all | Install every missing component, stopping at the first failure |
| `Ctrl+R` | Re-check | Check the machine again |
| `Ctrl+T` | | Switch between the dark and light theme |
| `F1` | | Show the key list |
| `Ctrl+Q` | | Quit |

An install leaves the UI, runs the setup script in the terminal so it can print and ask
for your password, and returns when you press Enter. The result card then says whether it
worked, and the list is checked again.

## Command line

```bash
./devenv doctor                 # check every component; exits 1 if anything is missing
./devenv doctor --format json   # the same report as JSON
./devenv install                # install the next missing component
./devenv install tmux-plugins   # install one component by id
./devenv install --all          # install every missing component
```

Every failing line in `doctor` prints the command that fixes it.

## What gets installed

| Step | Script | What it does |
| --- | --- | --- |
| 1 | `01-install-homebrew.sh` | Homebrew |
| 2 | `02-install-base-packages.sh` | `git`, `curl`, `node`, `pyenv`, `pyenv-virtualenv`, `pipx`, `tmux` |
| 3 | `03-install-python-cli-tools.sh` | `poetry`, `thefuck`, `autopep8` (via pipx) |
| 4 | `04-install-oh-my-zsh.sh` | Oh My Zsh |
| 5 | `05-install-zsh-plugins.sh` | `zsh-autosuggestions`, `zsh-syntax-highlighting`, `you-should-use`, `zsh-history-substring-search` |
| 6 | `06-install-codex-cli.sh` | OpenAI Codex CLI (`npm install -g @openai/codex`) |
| 7 | `07-install-claude-cli.sh` | Anthropic Claude Code CLI (`npm install -g @anthropic-ai/claude-code`) |
| 8 | `08-link-dotfiles.sh` | Symlinks `zsh/zshrc` and `tmux/tmux.conf` into `$HOME` |
| 9 | `09-install-tmux-plugins.sh` | TPM and the tmux plugins listed in `tmux/tmux.conf` |
| 10 | `10-install-iterm2.sh` | iTerm2, plus the "Dev" profile from `iterm2/profile.json` |

Each script can also be run on its own, in order. The doctor has one component per script.

## tmux

The prefix is the default `Ctrl-b`. Mouse support is on, and selecting text
with the mouse copies it to the macOS clipboard.

| Keys | Action |
| --- | --- |
| `prefix` `\|` or `prefix` `%` | Split side by side (in the current directory) |
| `prefix` `-` or `prefix` `"` | Split stacked (in the current directory) |
| `prefix` arrow, or `Alt` + arrow | Move between panes |
| `Shift` + left / right | Previous / next window |
| `prefix` `Ctrl` + arrow | Resize the current pane |
| `prefix` `r` | Reload `~/.tmux.conf` |
| `prefix` `Ctrl-s` / `Ctrl-r` | Save / restore sessions now |
| `prefix` `I` / `U` | Install / update plugins |

Sessions are saved every 15 minutes and restored when tmux starts
(`tmux-resurrect` + `tmux-continuum`), so they survive a reboot.

## iTerm2

`iterm2/profile.json` is an iTerm2 [dynamic profile](https://iterm2.com/documentation-dynamic-profiles.html)
named "Dev". Edits to the file show up in iTerm2 immediately. It sets:

- Left Option key sends `Esc+`, so the `Alt` + arrow tmux bindings work (right Option still types special characters)
- 50,000 lines of scrollback, and new tabs open in the previous tab's directory
- `xterm-256color`, mouse reporting on, bell silenced, 140x40 window

Font and colors are inherited from iTerm2's default profile. The script makes
"Dev" the default profile if iTerm2 is closed when it runs; otherwise use
Settings > Profiles > Dev > Other Actions > Set as Default.

## Notes

- Scripts are idempotent: they skip work when tools are already installed.
- `08-link-dotfiles.sh` backs up an existing `~/.zshrc` or `~/.tmux.conf` before replacing it with a symlink.
- Docker Desktop is not installed automatically (GUI/cask install). The `docker` zsh plugin can still be enabled without it.

## Development

The Python package follows the layout of
[project-template](https://github.com/espin086/project-template): pure logic in
`src/devenv/core/`, the public API at the package root, and two thin adapters, `cli/` and
`tui/`. Colors live only in `tui/theme.py`. Tests enforce both rules.

```bash
make install   # uv sync
make check     # ruff, mypy, pytest with coverage
```

## Sources

- OpenAI Codex CLI docs: https://developers.openai.com/codex/cli/
- Anthropic Claude Code setup docs: https://docs.anthropic.com/en/docs/claude-code/setup
- tmux plugin manager: https://github.com/tmux-plugins/tpm
