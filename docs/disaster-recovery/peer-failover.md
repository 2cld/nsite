---
title: Peer Failover Runbook
description: Procedure for temporarily promoting a surviving federation peer to host critical services when a primary site experiences an extended outage.
domain: disaster-recovery
criticality: critical
---

# Peer Failover Runbook

Use this runbook when a primary site (e.g., `site-alpha`) experiences an extended power, fiber, or hardware outage exceeding its **RTO Target**, and critical services must temporarily run on its surviving peer (`site-bravo`).

## Step 1: Confirm Primary Site Outage

Verify that `site-alpha` is genuinely unreachable and not simply experiencing a transient flap, preventing split-brain database writes:

1. Check `site-charlie` witness alerts and ZeroTier Central peer status (`zerotier-cli peers`).
2. Confirm `site-alpha`'s `cloudflared` connector shows **Down** in the Cloudflare Zero Trust dashboard.

## Step 2: Hydrate Service Definitions & Latest State on Peer

On the surviving peer (`site-bravo`), restore the failed site's latest Restic snapshot into an isolated failover directory (`/srv/failover-alpha`):

```bash
export RESTIC_REPOSITORY="sftp:backup-alpha@10.147.17.20:/data"
export RESTIC_PASSWORD_FILE="/root/.restic-pass"

sudo mkdir -p /srv/failover-alpha
sudo restic restore latest --target /srv/failover-alpha
```

## Step 3: Cut Over Ingress Tunnels

1. Start the restored Docker Compose stack on `site-bravo` using its failover override file (`docker compose -f docker-compose.yml -f docker-compose.failover.yml up -d`).
2. Point the Cloudflare Tunnel route (or DNS CNAME) for critical hostnames to `site-bravo`'s `cloudflared` instance.

## Step 4: Failback & State Reconciliation

Once `site-alpha` is repaired and back online:

1. Quiesce (stop) the failover containers on `site-bravo` so no new writes occur.
2. Push the updated `/srv/failover-alpha/srv/data` state back to `site-alpha` via `rsync -avz` over ZeroTier.
3. Revert Cloudflare Tunnel routing back to `site-alpha` and start primary services.
