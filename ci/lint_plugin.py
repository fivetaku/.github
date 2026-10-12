#!/usr/bin/env python3
"""Syntax gate for tracked plugin files (stdlib only).

- *.json  : must parse
- *.sh    : `bash -n` must pass
- *.py    : must compile
- commands/skills frontmatter: no AskUserQuestion in allowed-tools
  (delegated to validate_commands.py next to this file)

Usage: python3 lint_plugin.py [repo_dir]   (default: cwd)
Exit 0 = clean, 1 = violations.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def tracked(root):
    out = subprocess.run(["git", "-C", root, "ls-files", "-z"],
                         capture_output=True, check=True).stdout
    return [p for p in out.decode().split("\0") if p]


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    errors = []
    files = tracked(root)
    for rel in files:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        if rel.endswith(".json"):
            try:
                with open(path, encoding="utf-8") as f:
                    json.load(f)
            except (ValueError, UnicodeDecodeError) as e:
                errors.append(f"{rel}: invalid JSON — {e}")
        elif rel.endswith(".sh"):
            r = subprocess.run(["bash", "-n", path], capture_output=True, text=True)
            if r.returncode:
                errors.append(f"{rel}: bash -n failed — {r.stderr.strip()}")
        elif rel.endswith(".py"):
            try:
                with open(path, "rb") as f:
                    compile(f.read(), rel, "exec")
            except SyntaxError as e:
                errors.append(f"{rel}: Python syntax error — {e}")

    md = [os.path.join(root, p) for p in files
          if p.endswith(".md") and (p.startswith("commands/") or
                                    (p.startswith("skills/") and p.endswith("/SKILL.md")))]
    if md:
        r = subprocess.run([sys.executable, os.path.join(HERE, "validate_commands.py"), *md])
        if r.returncode:
            errors.append("allowed-tools contains AskUserQuestion (see output above)")

    for e in errors:
        print(f"ERROR: {e}")
    print(f"lint_plugin: {len(files)} tracked file(s), {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
