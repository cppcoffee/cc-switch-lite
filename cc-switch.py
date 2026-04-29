#!/usr/bin/env python3
"""
Claude Code configuration switcher.

Switch between multiple Claude Code provider configurations by swapping
settings.json files in ~/.claude/.

Usage:
    python cc-switch.py list              List all available providers
    python cc-switch.py <name>            Switch to the named provider
    python cc-switch.py current           Show current active provider
    python cc-switch.py save <name>       Save current settings as a provider
    python cc-switch.py delete <name>     Delete a provider config
"""

import json
import sys
from pathlib import Path

CC_DIR = Path.home() / ".claude"
SETTINGS = CC_DIR / "settings.json"
STATE_FILE = CC_DIR / ".cc-switch-state"
PREFIX = "settings.json."
_RESERVED = {"bak"}


def _provider_path(name):
    """Return the full path for a named provider config file."""
    return CC_DIR / f"{PREFIX}{name}"


def _read_json(path):
    """Read a JSON file, return dict or None on failure."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error reading {path}: {e}", file=sys.stderr)
        return None


def _write_json(path, data):
    """Write a dict to a JSON file with indentation."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def _config_info(config):
    """Extract display info from a config dict."""
    env = config.get("env", {})
    return env.get("ANTHROPIC_BASE_URL", "?"), config.get("model", "?")


def _confirm(prompt):
    """Ask a y/N confirmation. Returns True if confirmed."""
    answer = input(prompt)
    return answer.strip().lower() in ("y", "yes")


def list_providers():
    """Return list of (name, path) tuples for all provider config files."""
    providers = []
    for entry in sorted(CC_DIR.iterdir()):
        if entry.is_file() and entry.name.startswith(PREFIX):
            name = entry.name[len(PREFIX):]
            if name and name not in _RESERVED:
                providers.append((name, entry))
    return providers


def _detect_current():
    """Detect which provider is active via state file, falling back to ANTHROPIC_BASE_URL match."""
    # Try state file first
    try:
        if STATE_FILE.exists():
            name = STATE_FILE.read_text(encoding="utf-8").strip()
            if _provider_path(name).exists():
                return name
    except OSError:
        pass

    # Fallback: match by ANTHROPIC_BASE_URL
    active = _read_json(SETTINGS)
    if active is None:
        return None
    active_url = active.get("env", {}).get("ANTHROPIC_BASE_URL", "")

    for name, path in list_providers():
        candidate = _read_json(path)
        if candidate is None:
            continue
        candidate_url = candidate.get("env", {}).get("ANTHROPIC_BASE_URL", "")
        if active_url and candidate_url and active_url == candidate_url:
            return name
    return None


def cmd_list():
    """List all available providers and mark the current one."""
    current = _detect_current()
    providers = list_providers()
    if not providers:
        print("No saved providers found.")
        print(f"Place config files as {CC_DIR}/{PREFIX}<name>")
        return
    for name, _ in providers:
        marker = " [active]" if name == current else ""
        print(f"  {name}{marker}")


def cmd_current():
    """Show the currently active provider."""
    name = _detect_current()
    if name:
        print(f"Current provider: {name}")
        return

    print("Unknown (no matching provider file found)")
    config = _read_json(SETTINGS)
    if config:
        base_url, model = _config_info(config)
        print(f"  base_url: {base_url}")
        print(f"  model:    {model}")


def cmd_switch(target: str):
    """Switch to the named provider config."""
    target_path = _provider_path(target)
    if not target_path.exists():
        print(f"Provider '{target}' not found.", file=sys.stderr)
        print("Available:", file=sys.stderr)
        for name, _ in list_providers():
            print(f"  {name}", file=sys.stderr)
        sys.exit(1)

    new_config = _read_json(target_path)
    if new_config is None:
        sys.exit(1)

    old_provider = _detect_current()

    # Backup current settings
    old_config = _read_json(SETTINGS)
    if old_config is not None:
        _write_json(CC_DIR / f"{PREFIX}bak", old_config)

    _write_json(SETTINGS, new_config)
    STATE_FILE.write_text(target, encoding="utf-8")

    base_url, model = _config_info(new_config)
    print(f"Switched to '{target}'")
    if old_provider and old_provider != target:
        print(f"  (was '{old_provider}')")
    print(f"  base_url: {base_url}")
    print(f"  model:    {model}")


def cmd_save(name: str):
    """Save current active settings.json as a named provider."""
    config = _read_json(SETTINGS)
    if config is None:
        print(f"No valid config at {SETTINGS}", file=sys.stderr)
        sys.exit(1)

    target_path = _provider_path(name)
    if target_path.exists():
        if not _confirm(f"Provider '{name}' already exists. Overwrite? [y/N]: "):
            print("Cancelled.")
            return

    _write_json(target_path, config)
    print(f"Saved current config as provider '{name}'")


def cmd_delete(name: str):
    """Delete a named provider config."""
    target_path = _provider_path(name)
    if not target_path.exists():
        print(f"Provider '{name}' does not exist.", file=sys.stderr)
        sys.exit(1)

    current = _detect_current()
    if name == current:
        print(f"Cannot delete the active provider '{name}'. "
              f"Switch to another provider first.", file=sys.stderr)
        sys.exit(1)

    if not _confirm(f"Delete provider '{name}'? [y/N]: "):
        print("Cancelled.")
        return
    target_path.unlink()
    print(f"Deleted provider '{name}'")


def main():
    if len(sys.argv) < 2:
        print(__doc__.strip())
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd in ("-h", "--help", "help"):
        print(__doc__.strip())
        return

    if cmd in ("list", "current"):
        {"list": cmd_list, "current": cmd_current}[cmd]()
        return

    if cmd in ("save", "delete"):
        if len(sys.argv) < 3:
            print(f"Usage: python cc-switch.py {cmd} <name>", file=sys.stderr)
            sys.exit(1)
        {"save": cmd_save, "delete": cmd_delete}[cmd](sys.argv[2])
        return

    # Treat as a switch command
    cmd_switch(cmd)


if __name__ == "__main__":
    main()
