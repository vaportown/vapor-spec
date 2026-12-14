#!/usr/bin/env bash
# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

# Compare fixed examples, without executing commands from the documentation.
set -euo pipefail
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_OBJECT_DIRECTORY GIT_ALTERNATE_OBJECT_DIRECTORIES
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null PYTHONDONTWRITEBYTECODE=1
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
work=$(mktemp -d)
work=$(cd "$work" && pwd -P)
trap 'rm -rf -- "$work"' EXIT

compare() {
  cumulus spec "$@" > "$work/native"
  python3 "$root/tool/vapor_spec" "$@" > "$work/python"
  diff -u "$work/python" "$work/native"
}

expect_failure() {
  local expected=$1 status=0
  shift
  cumulus spec "$@" > "$work/report" || status=$?
  if [[ $status != "$expected" ]]; then
    cat "$work/report" >&2
    printf 'Expected exit %s for cumulus spec %s, got %s\n' "$expected" "$*" "$status" >&2
    exit 1
  fi
}

compare build --check
compare check
compare platforms --check
compare platforms --table --platform windows-x64
compare platforms --feature mobile
compare show trail.identity.one-per-session
compare find plan note
compare status --proposed
expect_failure 2 show trail.identity.unknown

# Use the committed bytes even when a contributor has local index edits.
revision=$(git rev-parse HEAD)
git show "$revision:index.json" > "$work/index.json"
git init --quiet --template= "$work/product"
cd "$work/product"
cumulus spec sync ../index.json --commit "$revision"
printf '%s\n' '{"components":["core"]}' > .spec/repo.json
printf '%s\n' 'spec[ref trail.identity.one-per-session]' 'account' > example.md
git add -- example.md
cumulus spec ledger --init
cumulus spec check --verify-pin "$root" > /dev/null
compare check --json
compare uses account --lines
compare rollup --spec-root "$root" --critical --json .

# A matching local checksum cannot establish which commit supplied the file.
sed 's|"file": "behaviour/trail.md"|"file": "behaviour/other.md"|' ../index.json > ../changed.json
cumulus spec sync ../changed.json --commit "$revision"
cumulus spec check > /dev/null
expect_failure 1 check --verify-pin "$root"
grep -Fq "differs from the index at $revision" "$work/report"
