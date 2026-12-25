#!/usr/bin/env bash
set -euo pipefail

# The repository's check command: syntax and lint for every tracked shell file.
# CI runs this same script. Any finding fails; settings are in .shellcheckrc.
#
# Usage: tests/lint.sh

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

for tool in shellcheck zsh; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    printf '❌ %s is required to lint this repository.\n' "$tool" >&2
    exit 1
  fi
done

bash_files=()
while IFS= read -r -d '' file; do
  bash_files+=("$file")
done < <(git ls-files -z -- '*.sh')

zsh_files=(zsh/.zshrc zsh/.zprofile zsh/.zshenv)

if [[ "${#bash_files[@]}" -eq 0 ]]; then
  printf '❌ No shell scripts found; the file list is broken.\n' >&2
  exit 1
fi

status=0

for file in "${bash_files[@]}"; do
  bash -n "$file" || status=1
done

# ShellCheck does not support zsh, so these get a syntax check only.
for file in "${zsh_files[@]}"; do
  zsh -n "$file" || status=1
done

shellcheck "${bash_files[@]}" || status=1

if [[ "$status" -ne 0 ]]; then
  printf '❌ Lint failed.\n' >&2
  exit "$status"
fi

printf '✅ %d bash and %d zsh files are clean.\n' "${#bash_files[@]}" "${#zsh_files[@]}"
