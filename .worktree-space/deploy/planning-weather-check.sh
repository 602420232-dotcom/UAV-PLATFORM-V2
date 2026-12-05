#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "$0")/../.." && pwd -P)"
repo="$root/uav-platform-v2"
case "${1:-}" in up|smoke) ;; *) echo 'Expected up or smoke' >&2; exit 64;; esac
if [[ ! -f "$root/.worktree-space/worktree-space.json" ]] \
   || [[ ! -f "$repo/.git" && ! -d "$repo/.git" ]] \
   || [[ ! -f "$repo/tests/acceptance/planning-weather/deploy.sh" ]]; then
  echo 'Isolated planning-weather acceptance checkout or runner not ready' >&2
  exit 66
fi
cd -- "$repo"
exec bash tests/acceptance/planning-weather/deploy.sh "$@"
