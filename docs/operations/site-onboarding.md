---
title: Site Onboarding Runbook
description: Standard operating procedure for provisioning, securing, and peering a new NetStack federation node.
domain: operations
criticality: high
---

# Site Onboarding Runbook

Follow this procedure when adding a new bare-metal node or cloud witness to the NetStack federation.

## Step 1: Base OS & Firewall Hardening

Provision Ubuntu 24.04 LTS on the target host and lock down the host firewall so management services listen only on the ZeroTier overlay interface (`zt+`):

```bash
sudo apt update && sudo apt install -y ufw fail2ban curl git zfsutils-linux restic docker.io docker-compose-v2

# Default deny inbound WAN traffic
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw enable
```

## Step 2: Join ZeroTier Federation Mesh

Install the ZeroTier client, join the private federation network, and authorize the node's static overlay IP in ZeroTier Central:

```bash
curl -s https://install.zerotier.com | sudo bash
sudo zerotier-cli join <YOUR_ZEROTIER_NETWORK_ID>

# Allow SSH and federation monitoring strictly over ZeroTier
sudo ufw allow in on zt+ to any port 22 proto tcp
sudo ufw allow in on zt+ to any port 9100 proto tcp
```

## Step 3: Configure Reciprocal Backup Target

Create a dedicated, quota-limited ZFS dataset and restricted SFTP backup user on the host so its peer can push encrypted snapshots:

```bash
# Example on storage pool 'tank' for peer 'alpha'
sudo zfs create -o quota=2T -o compression=lz4 tank/federation-backups/alpha
sudo useradd -m -s /usr/sbin/nologin backup-alpha
sudo chown root:root /tank/federation-backups
sudo mkdir -p /tank/federation-backups/alpha/data
sudo chown backup-alpha:backup-alpha /tank/federation-backups/alpha/data
```

## Step 4: Register Node in Federation Matrix

Add the new node's Site ID, ZeroTier IP, Cloudflare Tunnel ID, and backup pairing to `docs/reference/site-matrix.md` and `docs/reference/port-ip-registry.md`, then commit to `main` to update both the human docs and `llms-full.txt`.
