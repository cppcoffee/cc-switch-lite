# cc-switch

Fast provider configuration switcher for Claude Code.

## Prerequisites

1. **Python 3.8+** — uses only built-in modules (`json`, `sys`, `pathlib`). No third-party packages required.
2. **Multiple provider config files** — place `settings.json.<name>` files under `~/.claude/`.

Example config (`~/.claude/settings.json.deepseek`):

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://api.deepseek.com/anthropic",
    "ANTHROPIC_AUTH_TOKEN": "sk-xxxxxxxxxxxxxxxx",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"
  },
  "model": "deepseek-v4-pro",
  "enabledPlugins": {
    "rust-analyzer-lsp@claude-plugins-official": true
  }
}
```

## Quick Setup

```bash
# Create a symlink so you can use cc-switch anywhere
ln -s "$(pwd)/cc-switch.py" /usr/local/bin/cc-switch
```

After that, you can run `cc-switch` directly:

```bash
cc-switch list
cc-switch deepseek
```

## Usage

```bash
# List all available providers
cc-switch list

# Show the currently active provider
cc-switch current

# Switch to a provider
cc-switch deepseek
cc-switch glm

# Save the active config as a new provider
cc-switch save myprovider

# Delete a provider config
cc-switch delete myprovider

# Show help
cc-switch --help
```

## How it works

- Provider configs live as `~/.claude/settings.json.<name>` files
- The active config is always `~/.claude/settings.json` (the file Claude Code reads)
- On switch, the previous config is backed up to `~/.claude/settings.json.bak`
- `~/.claude/.cc-switch-state` tracks the current provider name to avoid ambiguity
