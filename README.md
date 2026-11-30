# My Development Environment

Shell, tmux and iTerm2 configuration, plus a repeatable macOS bootstrap.

## Layout

```
zsh/zshrc          Oh My Zsh config, linked to ~/.zshrc
tmux/tmux.conf     tmux config, linked to ~/.tmux.conf
iterm2/profile.json iTerm2 "Dev" profile, linked into iTerm2's DynamicProfiles folder
scripts/           Numbered macOS setup scripts and shared helpers (lib.sh)
```

## Quick start

```bash
./scripts/setup-macos.sh
```

Then restart your terminal (or run `exec zsh`).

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

Each script can also be run on its own, in order.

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

## Sources

- OpenAI Codex CLI docs: https://developers.openai.com/codex/cli/
- Anthropic Claude Code setup docs: https://docs.anthropic.com/en/docs/claude-code/setup
- tmux plugin manager: https://github.com/tmux-plugins/tpm
