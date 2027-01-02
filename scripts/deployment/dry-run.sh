#!/bin/bash
# Manual operator utility: compare staged release without changing live files.
set -euo pipefail
base="$HOME/domains/wallnfloor.com"
digest="${1:-}"
[[ "$digest" =~ ^[0-9a-f]{64}$ ]]
stage="$base/wallnfloor-release/release-$digest"
live="$base/public_html"
[[ -d "$stage" && ! -L "$stage" && -d "$live" && ! -L "$live" ]]
python3 "$(dirname "$0")/validate-release.py" "$stage" >/dev/null
rsync -rnic --delete --itemize-changes -- "$stage/" "$live/"
