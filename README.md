<p align="center">
  <img src="docs/assets/banner.svg" alt="my-development-environment: a new Mac, set up for development with one command" width="100%">
</p>

**Turn a fresh Mac into a working development machine with one command, and check at any time what is installed and what is missing.**

[![CI](https://github.com/espin086/my-development-environment/actions/workflows/ci.yml/badge.svg)](https://github.com/espin086/my-development-environment/actions/workflows/ci.yml)
[![License](https://img.shields.io/github/license/espin086/my-development-environment)](https://github.com/espin086/my-development-environment/blob/main/LICENSE)

## Why it matters

A new Mac, or a machine that drifted, takes an afternoon of installing tools, copying dotfiles and remembering which step came first, and nothing tells you what is still missing. This project keeps the whole setup in the repository: ten ordered steps that skip anything already installed, and a checker that lists each component as installed, incomplete or missing with the command that fixes it. The same machine can be rebuilt the same way every time.

## What you can do with it

| You want to | my-development-environment gives you |
|---|---|
| Set up a new Mac | One command installs ten components in order: Homebrew, base packages, Python tools, Oh My Zsh, zsh plugins, the Codex and Claude Code CLIs, linked dotfiles, tmux plugins and iTerm2 |
| See what is missing | A checklist, in a terminal app or on the command line, with the fix next to each gap |
| Install only one piece | Install a single component by its id, or run any numbered script on its own |
| Use one shell setup everywhere | A zsh config with autosuggestions and syntax highlighting, and a tmux config with mouse support, split keys and sessions that survive a reboot |
| Start from a good terminal | An iTerm2 "Dev" profile with 50,000 lines of scrollback, and Option keys that work with the tmux bindings |
| Run it again safely | Scripts skip what is installed, and existing dotfiles are backed up before they are linked |

## See it in action

The terminal app lists the ten components and installs from the same screen:

![The devenv terminal UI](docs/assets/tui-dark.svg)

The check on the command line (`./devenv doctor`), run on a laptop with the dotfiles not yet linked:

```text
✓ Installed   Homebrew          All set
✓ Installed   Base packages     All set
✓ Installed   Python CLI tools  All set
✓ Installed   Oh My Zsh         All set
✓ Installed   Zsh plugins       All set
✓ Installed   Codex CLI         All set
✓ Installed   Claude Code CLI   All set
✗ Missing     Dotfile links     Missing: ~/.zshrc, ~/.tmux.conf
                                Fix: devenv install dotfiles
✓ Installed   tmux plugins      All set
~ Incomplete  iTerm2            Missing: Dev profile
                                Fix: devenv install iterm2

8 of 10 components installed. Next: Dotfile links.
```

## Get started

```bash
git clone https://github.com/espin086/my-development-environment.git
cd my-development-environment
```

Then pick one way to install:

```bash
./devenv                 # terminal app: opens a checklist and installs from it
./devenv install --all   # or without the UI: installs every missing component
```

The launcher fetches uv if it is missing. When the install finishes, reload the shell with `exec zsh`.

## How it works

Each setup step is a numbered shell script in `scripts/`. A small Python package, `devenv`, knows the ten components, checks the machine for each one and runs the matching script. The command line and the terminal app are two thin front ends over the same checks. `scripts/setup-macos.sh` runs all the scripts without Python.

**Built with**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![uv](https://img.shields.io/badge/uv-DE5FE9?logo=uv&logoColor=white)
![Typer](https://img.shields.io/badge/Typer-000000?logo=typer&logoColor=white)
![Textual](https://img.shields.io/badge/Textual-3F4FD9)
![Homebrew](https://img.shields.io/badge/Homebrew-FBB040?logo=homebrew&logoColor=black)
![tmux](https://img.shields.io/badge/tmux-1BB91F?logo=tmux&logoColor=white)
![Zsh](https://img.shields.io/badge/Zsh-F15A24?logo=zsh&logoColor=white)
![iTerm2](https://img.shields.io/badge/iTerm2-000000?logo=iterm2&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-D7FF64?logo=ruff&logoColor=black)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?logo=githubactions&logoColor=white)

## Status and roadmap

**In use.** It is the setup for the author's own Mac, with CI running lint, types and tests on Ubuntu and macOS. The scripts target macOS only.

## For developers

### Layout

```
zsh/zshrc           Oh My Zsh config, linked to ~/.zshrc
tmux/tmux.conf      tmux config, linked to ~/.tmux.conf
iterm2/profile.json iTerm2 "Dev" profile, linked into iTerm2's DynamicProfiles folder
scripts/            Numbered macOS setup scripts and shared helpers (lib.sh)
devenv              Launcher for the terminal UI and CLI (installs uv if needed)
src/devenv/         Python package: pure core, system layer, CLI and terminal UI
tests/              Unit, CLI, headless UI and architecture tests
```

### Install options

The launcher needs nothing installed first: it fetches [uv](https://docs.astral.sh/uv/) if it is missing, and uv brings its own Python. To install without Python, run the plain script `./scripts/setup-macos.sh`; the install command is under Get started.

### Terminal UI

The screen lists the ten components with their state: installed, incomplete (some parts missing) or missing. Each line says what is absent.

| Key | Button | Action |
| --- | --- | --- |
| `Ctrl+N` | Install next | Install the first missing component, in install order |
| `Ctrl+S` | Install selected | Install the highlighted component |
| `Ctrl+A` | Install all | Install every missing component, stopping at the first failure |
| `Ctrl+R` | Re-check | Check the machine again |
| `Ctrl+T` | | Switch between the dark and light theme |
| `F1` | | Show the key list |
| `Ctrl+Q` | | Quit |

An install leaves the UI, runs the setup script in the terminal so it can print and ask for your password, and returns when you press Enter. The result card then says whether it worked, and the list is checked again.

### Command line

```bash
./devenv doctor                 # check every component; exits 1 if anything is missing
./devenv doctor --format json   # the same report as JSON
./devenv install                # install the next missing component
./devenv install tmux-plugins   # install one component by id
./devenv install --all          # install every missing component
```

Every failing line in `doctor` prints the command that fixes it.

### What gets installed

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

### tmux

The prefix is the default `Ctrl-b`. Mouse support is on, and selecting text with the mouse copies it to the macOS clipboard.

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

Sessions are saved every 15 minutes and restored when tmux starts (`tmux-resurrect` + `tmux-continuum`), so they survive a reboot.

### iTerm2

`iterm2/profile.json` is an iTerm2 [dynamic profile](https://iterm2.com/documentation-dynamic-profiles.html) named "Dev". Edits to the file show up in iTerm2 immediately. It sets:

- Left Option key sends `Esc+`, so the `Alt` + arrow tmux bindings work (right Option still types special characters)
- 50,000 lines of scrollback, and new tabs open in the previous tab's directory
- `xterm-256color`, mouse reporting on, bell silenced, 140x40 window

Font and colors are inherited from iTerm2's default profile. The script makes "Dev" the default profile if iTerm2 is closed when it runs; otherwise use Settings > Profiles > Dev > Other Actions > Set as Default.

### Notes

- Scripts are idempotent: they skip work when tools are already installed.
- `08-link-dotfiles.sh` backs up an existing `~/.zshrc` or `~/.tmux.conf` before replacing it with a symlink.
- Docker Desktop is not installed automatically (GUI/cask install). The `docker` zsh plugin can still be enabled without it.

### Development

The Python package follows the layout of [project-template](https://github.com/espin086/project-template): pure logic in `src/devenv/core/`, the public API at the package root, and two thin adapters, `cli/` and `tui/`. Colors live only in `tui/theme.py`. Tests enforce both rules.

```bash
make install   # uv sync --locked
make check     # ruff, mypy, pytest with coverage (floor 85%)
```

### Sources

- OpenAI Codex CLI docs: https://developers.openai.com/codex/cli/
- Anthropic Claude Code setup docs: https://docs.anthropic.com/en/docs/claude-code/setup
- tmux plugin manager: https://github.com/tmux-plugins/tpm

## License

MIT. See [LICENSE](LICENSE).
