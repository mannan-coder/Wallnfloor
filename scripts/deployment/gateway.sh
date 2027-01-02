#!/bin/bash
# Install manually outside the web root after review.
set -euo pipefail
umask 077
cmd="${SSH_ORIGINAL_COMMAND:-}"
case "$cmd" in
  healthcheck) echo WALLNFLOOR_DEPLOY_GATEWAY_OK ;;
  *)
    if [[ "$cmd" =~ ^stage-release\ ([0-9a-f]{64})$ ]]; then
      digest="${BASH_REMATCH[1]}"
      exec 9>"$HOME/.wallnfloor-deploy/deploy.lock"
      flock -n 9
      exec python3 "$HOME/.wallnfloor-deploy/receive-release.py" "$digest"
    fi
    if [[ "$cmd" =~ ^dry-run\ ([0-9a-f]{64})$ ]]; then
      digest="${BASH_REMATCH[1]}"
      exec 9>"$HOME/.wallnfloor-deploy/deploy.lock"
      flock -n 9
      exec bash "$HOME/.wallnfloor-deploy/dry-run.sh" "$digest"
    fi
    if [[ "$cmd" =~ ^activate-release\ ([0-9a-f]{64})$ ]]; then
      digest="${BASH_REMATCH[1]}"
      exec 9>"$HOME/.wallnfloor-deploy/deploy.lock"
      flock -n 9
      exec python3 "$HOME/.wallnfloor-deploy/activate-release.py" "$digest"
    fi
    echo "Access denied: unauthorized command" >&2
    exit 126
    ;;
esac
