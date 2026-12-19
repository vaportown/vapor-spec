#!/bin/sh
# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

# Check a product repository against the spec commit its pin names.
#
# Run from the product repository's root: ci-check.sh [BASE_REF]
# The tool and the index come from vapor-spec at the commit in .spec/lock.json,
# never from the checkout under test. With VAPOR_SPEC_DIR set to a local
# vapor-spec clone, that commit is read from the clone and no network is used.
set -eu

LOCK=.spec/lock.json
REMOTE=https://github.com/vaportown/vapor-spec.git

if [ ! -f "$LOCK" ]; then
  echo "$LOCK  is missing" >&2
  echo "  fix: pin the spec with 'vapor-spec sync INDEX_JSON --commit SHA'" >&2
  exit 2
fi

COMMIT=$(python3 -I -c 'import json, sys
value = json.load(open(sys.argv[1])).get("commit", "")
print(value if isinstance(value, str) else "")' "$LOCK")
case "$COMMIT" in
  *[!0-9a-f]* | "")
    echo "$LOCK  holds no spec commit" >&2
    echo "  fix: run 'vapor-spec sync INDEX_JSON --commit SHA' with the full commit SHA" >&2
    exit 2
    ;;
esac

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT INT TERM

if [ -n "${VAPOR_SPEC_DIR:-}" ]; then
  if ! git -C "$VAPOR_SPEC_DIR" archive -o "$WORK/spec.tar" "$COMMIT" tool index.json 2>/dev/null ||
    ! tar -x -f "$WORK/spec.tar" -C "$WORK"; then
    echo "$LOCK  names spec commit $COMMIT, which $VAPOR_SPEC_DIR does not have" >&2
    echo "  fix: run 'git fetch' in $VAPOR_SPEC_DIR, or unset VAPOR_SPEC_DIR" >&2
    exit 2
  fi
else
  git init -q "$WORK"
  if ! git -C "$WORK" fetch -q --depth 1 "$REMOTE" "$COMMIT"; then
    echo "$LOCK  names spec commit $COMMIT, which $REMOTE does not serve" >&2
    echo "  fix: pin a commit on the main branch of vaportown/vapor-spec" >&2
    exit 2
  fi
  git -C "$WORK" checkout -q FETCH_HEAD
fi

if ! cmp -s "$WORK/index.json" .spec/index.json; then
  echo ".spec/index.json  differs from the index of vapor-spec at $COMMIT" >&2
  echo "  fix: run 'vapor-spec sync INDEX_JSON --commit $COMMIT' with that commit's index.json" >&2
  exit 1
fi

case "${VAPOR_SPEC_REQUIRE_LEDGER:-false}" in
  true)
    # Read the same pinned check as data. No product file is rewritten.
    python3 -I "$(dirname "$0")/require-ledger.py" "$WORK/tool/vapor_spec" "$COMMIT" "${1:-}"
    ;;
  false)
    if [ -n "${1:-}" ]; then
      python3 -I "$WORK/tool/vapor_spec" check --diff-base "$1"
    else
      python3 -I "$WORK/tool/vapor_spec" check
    fi
    ;;
  *)
    echo "VAPOR_SPEC_REQUIRE_LEDGER must be true or false" >&2
    exit 2
    ;;
esac
