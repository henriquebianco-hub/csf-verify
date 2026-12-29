#!/usr/bin/env bash
# Repeat the cloud test with Claude Code: a fresh session per run, in a folder of its own.
#   reproducibility/cloud_cycle.sh claude-sonnet-5-5 5 ~/csfv-cloud
# Uses your own Claude Code sign-in or API key, and its usage. Skips runs that already exist.
set -euo pipefail
MODEL=$1; RUNS=$2; OUT=$(mkdir -p "$3" && cd "$3" && pwd)
REPO=$(cd "$(dirname "$0")/.." && pwd)
case "$OUT/" in "$REPO"/*) echo "Use a folder outside the repository, so the model can't see it."; exit 1;; esac
HV="$REPO/examples/nist-sp1353-halverston"
for i in $(seq "$RUNS"); do
  D="$OUT/$MODEL/run-$i"
  [ -e "$D/analysis-uc2.xlsx" ] && { echo "$D exists, skipped"; continue; }
  W=$(mktemp -d)   # the model works here, with a neutral path and nothing else in it
  mkdir -p "$W/attachments" "$W/output" "$D"
  cp "$REPO/reference/nist-sp1353-ipd/Use Case 2 - Full Prompt.txt" "$W/prompt.txt"
  cp "$HV"/*.docx "$HV"/*.xlsx "$W/attachments/"
  sed "s|<folder>|$W|g" "$REPO/reproducibility/cloud-task.md" > "$D/task.md"
  echo "$(date -u +%FT%TZ) $MODEL run $i"
  (cd "$W" && claude -p "$(cat "$D/task.md")" --model "$MODEL" --safe-mode --no-session-persistence \
      --tools "Bash,Read,Write,Edit" --allowedTools "Bash,Read,Write,Edit" \
      --output-format stream-json --verbose) > "$D/transcript.jsonl" || echo "run $i ended with an error"
  # The model could reach the repository through Bash. Its transcript shows whether it did.
  if grep -qF "$REPO" "$D/transcript.jsonl"; then echo "run $i: the transcript names the repository; look before using it"; fi
  if [ -f "$W/output/analysis-uc2.xlsx" ]; then cp "$W/output/analysis-uc2.xlsx" "$D/"; else echo "run $i wrote no workbook"; fi
  tail -n 1 "$D/transcript.jsonl" > "$D/run.json"   # model, time, tokens and cost
done
