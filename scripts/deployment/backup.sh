#!/bin/bash
# Manual operator utility; not exposed by the SSH gateway.
set -euo pipefail
umask 077
base="$HOME/domains/wallnfloor.com"
live="$base/public_html"
backups="$base/wallnfloor-backups"
[[ -d "$live" && ! -L "$live" && -d "$backups" && ! -L "$backups" ]]
exec 9>"$HOME/.wallnfloor-deploy/deploy.lock"
flock -n 9
tmp=$(mktemp "$backups/.backup.XXXXXXXX")
trap 'rm -f -- "$tmp"' EXIT
tar -czf "$tmp" -C "$live" .
gzip -t "$tmp"
name="$backups/wallnfloor-$(date -u +%Y%m%d-%H%M%S)-${tmp##*.}.tar.gz"
mv -- "$tmp" "$name"
sha256sum "$name" > "$name.sha256"
printf '%s\n' "$name"
