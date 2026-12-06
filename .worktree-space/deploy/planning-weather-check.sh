#!/usr/bin/env bash
# 定位 planning-weather 验收目录并转交其 deploy.sh。
# 支持两种布局：
#   1) 任务空间容器：<容器>/.worktree-space/deploy/ 本脚本，仓库在 <容器>/uav-platform-v2
#   2) 仓库自身：<仓库>/.worktree-space/deploy/ 本脚本，仓库即 <仓库>
set -euo pipefail

case "${1:-}" in up|smoke) ;; *) echo 'Expected up or smoke' >&2; exit 64;; esac

base="$(cd -- "$(dirname -- "$0")/../.." && pwd -P)"
runner_rel="tests/acceptance/planning-weather/deploy.sh"

has_git() { [[ -f "$1/.git" || -d "$1/.git" ]]; }

if has_git "$base/uav-platform-v2"; then
  layout="container"
  root="$base"
  repo="$base/uav-platform-v2"
elif has_git "$base"; then
  layout="repo"
  root="$base"
  repo="$base"
else
  echo "Not a checkout under container layout ($base/uav-platform-v2) or repository layout ($base)" >&2
  exit 66
fi

# 隔离验收只对任务空间容器有意义；仓库布局下没有也不需要 worktree-space.json
if [[ "$layout" == "container" && ! -f "$root/.worktree-space/worktree-space.json" ]]; then
  echo "Task space marker missing: $root/.worktree-space/worktree-space.json" >&2
  exit 66
fi

if [[ ! -f "$repo/$runner_rel" ]]; then
  echo "Acceptance runner missing: $repo/$runner_rel" >&2
  exit 66
fi

cd -- "$repo"
exec bash "$runner_rel" "$@"
