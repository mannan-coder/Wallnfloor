# Safe deletion and recovery policy

First deployment must not delete unknown live files. Compare staged release against the live root and separately record host-managed files. Only paths previously recorded in a verified deployed manifest may become deletion candidates; require explicit review and a verified backup before removal. Never use unrestricted rsync --delete for a live update. The existing dry run reports hypothetical deletions only.

Recovery preview verifies the backup digest and extracts regular files into a private temporary directory, rejecting traversal, links and special files. It does not restore live files or preserve all filesystem metadata. Review the recovery tree and compare it against the backup before designing a live restore transaction. Automatic rollback, managed deletion implementation, metadata restoration and server testing remain pending.
