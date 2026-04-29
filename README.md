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
python3 cc-switch.py list

# Show the currently active provider
python3 cc-switch.py current

# Switch to a provider
python3 cc-switch.py deepseek
python3 cc-switch.py glm

# Save the active config as a new provider
python3 cc-switch.py save myprovider

# Delete a provider config
python3 cc-switch.py delete myprovider

# Show help
python3 cc-switch.py --help
```

## How it works

- Provider configs live as `~/.claude/settings.json.<name>` files
- The active config is always `~/.claude/settings.json` (the file Claude Code reads)
- On switch, the previous config is backed up to `~/.claude/settings.json.bak`
- `~/.claude/.cc-switch-state` tracks the current provider name to avoid ambiguity
