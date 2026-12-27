#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
TARGET_DIR="${1:-${HOME}/.agents/skills}"
mkdir -p "$TARGET_DIR"

for sk in prd-to-design design-doc-impl design-doc-spec grilling codebase-design; do
  ln -sfn "$ROOT/skills/$sk" "$TARGET_DIR/$sk"
  echo "Linked $sk -> $TARGET_DIR/$sk"
done

echo "Done! Invoke /prd-to-design in Antigravity, Claude Code, or Codex."
