#!/bin/bash
set -eu
cd "$(dirname "$0")"
dest="$HOME/.agents/skills"
skills=(iterm-peer iterm-handoff)

# Check both destinations before installing either skill.
for skill in "${skills[@]}"; do
    target="$dest/$skill"
    if [[ ! -f "$skill/SKILL.md" ]]; then
        echo "Missing $skill/SKILL.md in the checkout." >&2
        exit 1
    fi
    if [[ -L "$target" ]] || { [[ -e "$target" ]] && ! diff -qr -x __pycache__ -x .DS_Store "$skill" "$target" >/dev/null; }; then
        echo "Existing installation at $target. Move it aside and rerun to update." >&2
        exit 1
    fi
done

mkdir -p "$dest"
for skill in "${skills[@]}"; do
    target="$dest/$skill"
    if [[ -d "$target" ]]; then
        echo "Already installed: $skill"
        continue
    fi
    mkdir "$target"
    cp -R "$skill/SKILL.md" "$skill/agents" "$skill/scripts" "$target/"
    echo "Installed $skill in $target"
done
