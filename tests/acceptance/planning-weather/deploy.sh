#!/usr/bin/env bash
set -euo pipefail
exec python -B tests/acceptance/planning-weather/runner.py "$@"
