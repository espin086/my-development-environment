"""The components this repo installs, in install order. One entry per setup script.

Pure: paths are built from the two roots the caller passes in, nothing is read from disk.
"""

from __future__ import annotations

from devenv.core.model import Component, Probe

ZSH_PLUGINS = (
    "zsh-autosuggestions",
    "zsh-syntax-highlighting",
    "you-should-use",
    "zsh-history-substring-search",
)
TMUX_PLUGINS = ("tpm", "tmux-sensible", "tmux-resurrect", "tmux-continuum")


def _commands(*names: str) -> tuple[Probe, ...]:
    return tuple(Probe("command", name, name) for name in names)


def _folders(root: str, names: tuple[str, ...]) -> tuple[Probe, ...]:
    return tuple(Probe("path", name, f"{root}/{name}") for name in names)


def components(home: str, repo: str) -> tuple[Component, ...]:
    """Return every component, with paths under ``home`` (the user) and ``repo`` (this checkout)."""
    profiles = f"{home}/Library/Application Support/iTerm2/DynamicProfiles"
    return (
        Component("homebrew", "Homebrew", "01-install-homebrew.sh", _commands("brew")),
        Component(
            "base-packages",
            "Base packages",
            "02-install-base-packages.sh",
            _commands("git", "curl", "node", "pyenv", "pipx", "tmux"),
        ),
        Component(
            "python-tools",
            "Python CLI tools",
            "03-install-python-cli-tools.sh",
            _commands("poetry", "thefuck", "autopep8"),
        ),
        Component(
            "oh-my-zsh",
            "Oh My Zsh",
            "04-install-oh-my-zsh.sh",
            (Probe("path", "~/.oh-my-zsh", f"{home}/.oh-my-zsh/oh-my-zsh.sh"),),
        ),
        Component(
            "zsh-plugins",
            "Zsh plugins",
            "05-install-zsh-plugins.sh",
            _folders(f"{home}/.oh-my-zsh/custom/plugins", ZSH_PLUGINS),
        ),
        Component("codex", "Codex CLI", "06-install-codex-cli.sh", _commands("codex")),
        Component("claude", "Claude Code CLI", "07-install-claude-cli.sh", _commands("claude")),
        Component(
            "dotfiles",
            "Dotfile links",
            "08-link-dotfiles.sh",
            (
                Probe("symlink", "~/.zshrc", f"{home}/.zshrc", f"{repo}/zsh/zshrc"),
                Probe("symlink", "~/.tmux.conf", f"{home}/.tmux.conf", f"{repo}/tmux/tmux.conf"),
            ),
        ),
        Component(
            "tmux-plugins",
            "tmux plugins",
            "09-install-tmux-plugins.sh",
            _folders(f"{home}/.tmux/plugins", TMUX_PLUGINS),
        ),
        Component(
            "iterm2",
            "iTerm2",
            "10-install-iterm2.sh",
            (
                Probe("path", "iTerm.app", "/Applications/iTerm.app"),
                Probe(
                    "symlink", "Dev profile", f"{profiles}/dev.json", f"{repo}/iterm2/profile.json"
                ),
            ),
        ),
    )
