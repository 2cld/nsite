---
title: Backup Verification & Maintenance
description: Scheduled integrity checks, automated Restic pruning, ZFS scrubbing, and test restore procedures.
domain: operations
criticality: critical
---

# Backup Verification & Maintenance

An untested backup is an unverified assumption. Every NetStack node executes automated weekly integrity checks and quarterly restore drills.

## Nightly Peer Backup Execution

Run this script via systemd timer (`02:00` local time) on the source node to push encrypted snapshots to its designated backup peer:

```bash
#!/usr/bin/env bash
set -euo pipefail

export RESTIC_REPOSITORY="sftp:backup-alpha@10.147.17.20:/data"
export RESTIC_PASSWORD_FILE="/root/.restic-pass"

# 1. Dump live databases before snapshotting
docker exec postgres pg_dumpall -U postgres > /srv/data/db-dumps/postgres-latest.sql

# 2. Push incremental encrypted snapshot over ZeroTier
restic backup /srv/data /opt/netstack --exclude-caches

# 3. Enforce retention policy (7 daily, 4 weekly, 12 monthly)
restic forget --keep-daily 7 --keep-weekly 4 --keep-monthly 12 --prune

# 4. Ping external dead-man switch on success
curl -fsS -m 10 --retry 3 "https://hc-ping.com<YOUR_HEALTHCHECK_UUID>" > /dev/null
```

## Weekly & Monthly Integrity Checks

* **Weekly Restic Metadata & Subset Read Check:** Run `restic check --read-data-subset=5%` every Sunday to verify repository index integrity and detect silent bit-rot on peer storage.
* **Monthly ZFS Pool Scrub:** Schedule `zpool scrub <pool_name>` on the first Sunday of every month on both `site-alpha` and `site-bravo` to verify checksums across all mirrored or RAIDZ vdevs.
* **Quarterly Sandbox Restore Test:** Restore a random database dump or configuration directory to `/tmp/restore-test` and verify file checksums and SQL schema loadability.
