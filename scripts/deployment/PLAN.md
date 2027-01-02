# Managed release plan

Run plan-release.py STAGE LIVE [PREVIOUS_MANIFEST] to produce a read-only JSON plan. Previous manifest must come from trusted deployment state, not the uploaded archive. Unknown live files are not deletion candidates. Existing unmanaged files with differing content require explicit adoption review, including first deployment. Drift and symlinks block automatic changes. The planner does not apply changes, authenticate a manifest, or implement rollback. Do not activate deployment until transaction and recovery tests pass.
