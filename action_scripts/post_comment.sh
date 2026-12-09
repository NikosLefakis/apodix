#!/usr/bin/env bash
# Post the Apodix report as one pull request comment, and update that same comment on later runs.
# Needs: GH_TOKEN, REPO (owner/name), PR_NUMBER, REPORT (path to the Markdown report). Never fails the job:
# a pull request from a fork has a read-only token, and then the report stays in the job summary only.
set -uo pipefail

marker="<!-- apodix-report -->"

if [ -z "${PR_NUMBER:-}" ]; then
  echo "Not a pull request, no comment posted."
  exit 0
fi
if [ ! -s "${REPORT:-}" ]; then
  echo "::warning::No Apodix report to post."
  exit 0
fi

body="$(printf '%s\n' "$marker"; cat "$REPORT")"

post() {
  local existing
  existing="$(gh api "repos/$REPO/issues/$PR_NUMBER/comments" --paginate \
    --jq ".[] | select(.body | contains(\"$marker\")) | .id" | sed -n '1p')" || return 1
  if [ -n "$existing" ]; then
    gh api -X PATCH "repos/$REPO/issues/comments/$existing" -f body="$body" > /dev/null
  else
    gh api -X POST "repos/$REPO/issues/$PR_NUMBER/comments" -f body="$body" > /dev/null
  fi
}

if post; then
  echo "Apodix report posted."
else
  echo "::warning::Could not post the Apodix comment (a pull request from a fork has a read-only token). The report is in the job summary."
fi
exit 0
