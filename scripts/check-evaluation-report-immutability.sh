#!/usr/bin/env bash
set -euo pipefail

base_ref="${REPORT_DIFF_BASE:-}"
head_ref="${REPORT_DIFF_HEAD:-HEAD}"

if [[ -z "$base_ref" ]]; then
  echo "Report immutability check not run: REPORT_DIFF_BASE is not set." >&2
  exit 2
fi

if [[ "$base_ref" =~ ^0+$ ]]; then
  echo "Report immutability check skipped: this push has no previous commit."
  exit 0
fi

if ! git rev-parse --verify "${base_ref}^{commit}" >/dev/null 2>&1; then
  echo "Report immutability check failed: base commit is unavailable: $base_ref" >&2
  exit 2
fi
if ! git rev-parse --verify "${head_ref}^{commit}" >/dev/null 2>&1; then
  echo "Report immutability check failed: head commit is unavailable: $head_ref" >&2
  exit 2
fi

violations=0
check_commit_diff() {
  local from_ref="$1"
  local to_ref="$2"
  local changed

  changed="$(git diff --no-renames --name-status "$from_ref" "$to_ref" -- docs/features)"
  while IFS=$'\t' read -r status path; do
    [[ -z "${status:-}" ]] && continue
    [[ "${path:-}" =~ ^docs/features/[^/]+/reports/ ]] || continue
    if [[ "$status" != "A" ]]; then
      echo "Existing evaluation report is immutable: $status $path" >&2
      violations=1
    fi
  done <<< "$changed"
}

# Compare the final tree to the PR/push base to reject edits to reports already
# present there. --no-renames makes a rename appear as a delete plus an add.
check_commit_diff "$base_ref" "$head_ref"

# Also inspect each first-parent commit so a report created and then edited in
# the same PR is rejected, even though it appears as an addition in the final diff.
while IFS= read -r commit; do
  parent="$(git rev-parse "${commit}^1" 2>/dev/null || true)"
  [[ -z "$parent" ]] && continue
  check_commit_diff "$parent" "$commit"
done < <(git rev-list --reverse --first-parent "${base_ref}..${head_ref}")

if [[ "$violations" -ne 0 ]]; then
  exit 1
fi

echo "Evaluation reports are immutable in the checked commit range."
