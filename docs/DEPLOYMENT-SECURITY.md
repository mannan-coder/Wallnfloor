# Deployment security

Keep the dedicated private key only in protected secrets or encrypted offline storage. Use pinned known_hosts and the existing forced-command gateway. Never disable host verification. Production environment and branch rules remain in force. The preflight accepts only the production ref and does not check out or execute repository code. No live file writes. Shared hosting is not a separate Unix security boundary. Rotate compromised credentials and remove the old authorized key. Transfer and rollback remain pending.
