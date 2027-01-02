# Hostinger deployment

Stage 1: production-only manual SSH preflight. Merge through protected PR after required checks pass. Run Hostinger deployment preflight on production and approve the environment if prompted. Expected: healthcheck succeeds and whoami is rejected with exit 126. No upload, deletion or live deployment occurs. Stage 2 (pending): clean release validation, restricted transfer, backup, rollback and dry run. Never enable automatic live deployment until these are tested.
