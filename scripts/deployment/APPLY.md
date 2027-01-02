# Offline apply prototype

The apply function updates only changed files, requires exact deletion approval, preserves unknown files and attempts rollback on exceptions or failed health checks. It uses per-file atomic replacement, not an atomic site switch. It is not exposed via SSH or a command-line entry point. Caller must ensure exclusive access, verified durable backup, trusted manifest and approved adoption. Temporary rollback data is not crash durable; interrupted or failed rollback requires manual recovery. Directory metadata and empty directories are not restored. Production activation remains blocked pending durable journal, failure injection, locking and remote integration.

WF-DEPLOY-12 adds a separate durable offline apply entry point in recovery-journal.py; see JOURNAL.md. This original temporary rollback prototype is retained for compatibility and must not be used for live hosting.
