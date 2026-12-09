#!/usr/bin/env bash
# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

# Repository hygiene for vaportown/vapor-spec: pinned workflows, the licence,
# and nothing in a tracked file that should not be public.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
FAIL=0
fail() { echo "FAIL: $*" >&2; FAIL=1; }

# 1. Every workflow declares top-level permissions and pins each action to a commit.
for wf in .github/workflows/*.yml .github/workflows/*.yaml; do
  [[ -f "$wf" ]] || continue
  grep -q '^permissions:' "$wf" || fail "$wf has no top-level 'permissions:'"
  while IFS= read -r line; do
    ref="$(printf '%s\n' "$line" | sed -nE 's/^[[:space:]]*(-[[:space:]]*)?uses:[[:space:]]*([^[:space:]#]+).*/\2/p')"
    [[ -z "$ref" || "$ref" == ./* ]] && continue
    [[ "$ref" =~ ^[^@]+@[0-9a-f]{40}$ ]] || fail "$wf uses '$ref', which is not pinned to a 40-character commit"
  done < <(grep -E '^[[:space:]]*(-[[:space:]]*)?uses:' "$wf" || true)
done

# 2. The licence is the MIT License.
head -n 1 LICENSE 2>/dev/null | grep -qx 'MIT License' || fail "LICENSE is missing or is not the MIT License"

# 3. Claude loads the agent instructions.
[[ "$(cat CLAUDE.md 2>/dev/null)" == "@AGENTS.md" ]] || fail "CLAUDE.md must contain only @AGENTS.md"

# 4. No machine paths and no retired organization links in the repository's own files.
#    The synced guides are checked in their home repository.
OWN_FILES="$(git ls-files -- . ':!STYLE.md' ':!WRITING.md' ':!AGENTS.md' ':!scripts/verify-repo.sh')"
if [[ -n "$OWN_FILES" ]]; then
  # shellcheck disable=SC2086
  if grep -nE '/Users/[A-Za-z0-9_.-]+/|/home/[a-z][a-z0-9_-]*/' $OWN_FILES; then
    fail "a tracked file holds a machine path"
  fi
  # shellcheck disable=SC2086
  if grep -nE 'github\.com/hraness/' $OWN_FILES; then
    fail "a tracked file links to the retired organization name"
  fi
fi

# 5. Owner input stays out of this repository.
[[ -z "$(git ls-files -- source)" ]] || fail "source/ must not be tracked: owner input is kept elsewhere"

# 6. The synced guides carry their header.
for guide in STYLE.md WRITING.md; do
  head -n 1 "$guide" 2>/dev/null | grep -qE "^<!-- synced from vaportown/\.github $guide sha256:[0-9a-f]{64} -->$" \
    || fail "$guide has no sync header"
done

if [[ "$FAIL" -ne 0 ]]; then
  exit 1
fi
echo "verify-repo OK"
