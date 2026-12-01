---
title: Bare-Metal Rebuild Runbook
description: Step-by-step break-glass procedure to restore a failed NetStack host from bare metal using Git configs and peer Restic backups.
domain: disaster-recovery
criticality: critical
---

# Bare-Metal Rebuild Runbook

Use this runbook when a NetStack host suffers total boot-drive or hardware failure and must be rebuilt onto fresh bare-metal hardware.

## Prerequisites

Before beginning bare-metal restoration on replacement hardware, verify you have:

1. **Age / Restic Repository Password:** Stored in your offline Bitwarden emergency kit.
2. **Git Deploy Key / PAT:** Read access to your infrastructure configuration repository (e.g., `gitea` or `github`).
3. **ZeroTier Network ID:** Access to the ZeroTier Central controller to authorize the newly provisioned node's overlay IP.

## Step 1: Provision Base Runtime (Layer 1)

Install a clean LTS Linux OS (e.g., Ubuntu 24.04 LTS), configure SSH access, and install core runtime dependencies:

```bash
sudo apt update && sudo apt install -y git curl zfsutils-linux restic docker.io docker-compose-v2
curl -s https://install.zerotier.com | sudo bash
sudo zerotier-cli join <YOUR_ZEROTIER_NETWORK_ID>
```

Authorize the new node in ZeroTier Central and assign its static overlay IP from the [Federation Site Matrix](../reference/site-matrix.md).

## Step 2: Restore Service Definitions (Layer 2)

Clone the Git-versioned infrastructure repository into `/opt/netstack` before restoring data volumes so directory permissions and mountpoints match expected paths:

```bash
sudo mkdir -p /opt/netstack
sudo chown USER:USER /opt/netstack
git clone <YOUR_CONFIG_REPO_URL> /opt/netstack
```

## Step 3: Restore Persistent Data State (Layer 3)

Pull the latest verified snapshot from the designated backup peer over the ZeroTier overlay interface:

```bash
export RESTIC_REPOSITORY="sftp:backup-user@10.147.17.20:/tank/federation-backups/alpha"
export RESTIC_PASSWORD_FILE="/root/.restic-pass"

# Verify repository integrity and list latest snapshots
restic snapshots

# Restore persistent application data to /srv/data
sudo restic restore latest --target /srv/data
```

## Step 4: Start Services & Verify Federation Health

Bring up the containerized stack and confirm ingress tunnels and cross-site heartbeats return to green:

```bash
cd /opt/netstack
docker compose up -d
docker compose ps
```
