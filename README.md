# My Development Environment

This repo stores local shell/editor setup and a repeatable macOS bootstrap flow.

## What gets installed

The scripts automate the parts used by `jj-zshrc`:

- Homebrew
- Base CLI packages (`git`, `curl`, `node`, `pyenv`, `pyenv-virtualenv`, `pipx`)
- Python CLIs used by zsh plugins (`poetry`, `thefuck`, `autopep8`)
- Oh My Zsh
- Oh My Zsh custom plugins (`zsh-autosuggestions`, `zsh-syntax-highlighting`, `you-should-use`, `zsh-history-substring-search`)
- OpenAI Codex CLI
- Anthropic Claude Code CLI
- Symlink of `jj-zshrc` to `~/.zshrc`

## Run the full setup (recommended)

```bash
./scripts/setup-macos.sh
```

## Ordered setup (manual)

Run these in order if you want to step through each stage:

```bash
./scripts/01-install-homebrew.sh
./scripts/02-install-base-packages.sh
./scripts/03-install-python-cli-tools.sh
./scripts/04-install-oh-my-zsh.sh
./scripts/05-install-zsh-plugins.sh
./scripts/06-install-codex-cli.sh
./scripts/07-install-claude-cli.sh
./scripts/08-link-dotfiles.sh
```

## Notes

- Scripts are idempotent: they skip work when tools are already installed.
- `08-link-dotfiles.sh` backs up an existing `~/.zshrc` before replacing it with a symlink.
- After setup, restart your terminal (or run `exec zsh`) to load the new shell configuration.
- Docker Desktop is not installed automatically (GUI/cask install). The `docker` zsh plugin can still be enabled without it.

## AI CLI install commands (standalone)

These are the same commands used by the scripts:

```bash
npm install -g @openai/codex
npm install -g @anthropic-ai/claude-code
```

Sources:
- OpenAI Codex CLI docs: https://developers.openai.com/codex/cli/
- Anthropic Claude Code setup docs: https://docs.anthropic.com/en/docs/claude-code/setup
