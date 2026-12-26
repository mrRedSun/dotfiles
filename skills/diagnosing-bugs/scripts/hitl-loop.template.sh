#!/usr/bin/env bash
# Human-in-the-loop reproduction loop.
# The agent copies this file and edits the steps below. The user runs the copy
# in their own terminal and follows the prompts. The agent then reads the
# answers from the file.
#
# Usage:
#   bash hitl-loop.sh [answers-file]     (default: <this script>.answers)
#
# Two helpers:
#   step "<instruction>"          → show instruction, wait for Enter
#   capture KEY "<question>"      → show question, save one line as KEY
#
# Each run starts the answers file again, with one KEY=VALUE line per capture.
# The last line is COMPLETE=yes; without it, the run was stopped early.
#
# The agent reads every captured value, so capture observations, and leave
# signing in to the user as a `step`.

set -euo pipefail

ANSWERS_FILE="${1:-$0.answers}"
: > "$ANSWERS_FILE"

step() {
  printf '\n>>> %s\n' "$1"
  read -r -p "    [Enter when done] " _
}

capture() {
  local key="$1" question="$2" answer
  printf '\n>>> %s\n' "$question"
  read -r -p "    > " answer
  printf '%s=%s\n' "$key" "$answer" >> "$ANSWERS_FILE"
}

# --- edit below ---------------------------------------------------------

step "Open the app at http://localhost:3000 and sign in."

capture ERRORED "Click the 'Export' button. Did it throw an error? (y/n)"

capture ERROR_MSG "Paste the first line of the error message (or 'none'):"

# --- edit above ---------------------------------------------------------

printf 'COMPLETE=yes\n' >> "$ANSWERS_FILE"
printf '\nDone. The answers are in %s\n' "$ANSWERS_FILE"
