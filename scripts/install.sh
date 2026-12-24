#!/usr/bin/env bash
# Install SkynetLabs Claude Code skills into ~/.claude/skills/
#
#   bash scripts/install.sh                 # install all skills
#   bash scripts/install.sh caveman qa      # install only named skills
#   COPY=1 bash scripts/install.sh          # copy instead of symlink
#
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS_SRC="$REPO_DIR/skills"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"

mkdir -p "$DEST"

# collect leaf skill dirs: skills/<category>/<skill>
# (read loop instead of mapfile: mapfile needs bash 4, stock macOS ships bash 3.2)
ALL=()
while IFS= read -r dir; do
  ALL+=("$dir")
done < <(find "$SKILLS_SRC" -mindepth 2 -maxdepth 2 -type d | sort)

WANT=("$@")
installed=0
skipped=0

for src in "${ALL[@]}"; do
  name="$(basename "$src")"
  if [ "${#WANT[@]}" -gt 0 ]; then
    match=0
    for w in "${WANT[@]}"; do [ "$w" = "$name" ] && match=1; done
    [ "$match" -eq 1 ] || continue
  fi

  target="$DEST/$name"
  if [ -e "$target" ] || [ -L "$target" ]; then
    echo "  skip (exists): $name"
    skipped=$((skipped+1))
    continue
  fi

  if [ "${COPY:-0}" = "1" ]; then
    cp -r "$src" "$target"
  else
    ln -s "$src" "$target" 2>/dev/null || cp -r "$src" "$target"
  fi
  echo "  + $name"
  installed=$((installed+1))
done

echo ""
echo "Done. Installed $installed, skipped $skipped → $DEST"
echo "Open Claude Code; skills are detected live. Invoke with /<skill-name> or let Claude auto-load them."
