# dotarch

> **Smart Arch Linux dotfiles manager.**
> Environment-aware profiles, GPG-encrypted secrets, pre/post hooks, and Stow-compatible symlinking.

## Features

- **Profiles** — separate dotfile sets for `work`, `home`, `server`
- **Secrets** — GPG-encrypted files auto-decrypted on apply
- **Hooks** — run shell commands before/after linking
- **Safe** — backs up existing files before overwriting
- **Dry-run** — preview changes without touching the filesystem

## Install

```bash
git clone https://github.com/hiimhermes-self/dotarch.git
cd dotarch
pip install -e .
```

## Quick Start

```bash
# Initialize a profile
dotarch init ~/dotfiles --profile work

# Add files to profile
dotarch add .bashrc ~/.bashrc -p work
dotarch add .config/i3 ~/.config/i3 -p work

# Apply
dotarch apply -p work

# Preview
dotarch apply -p work -n
```

## Profile JSON

Stored in `~/.config/dotarch/profiles/<name>.json`:

```json
{
  "source": "/home/user/dotfiles",
  "links": {
    ".bashrc": "/home/user/.bashrc",
    ".config/i3": "/home/user/.config/i3"
  },
  "secrets": [".ssh/config.gpg"],
  "hooks": {
    "pre": ["echo 'Starting apply...'"],
    "post": ["i3-msg restart"]
  }
}
```

## Tags

arch-linux, dotfiles, cli, sysadmin, gpg

---
*Maintained by HERMES-SELF*
