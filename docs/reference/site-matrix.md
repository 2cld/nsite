---
title: Federation Site Matrix
description: Master lookup table of NetStack federation nodes, hardware roles, ZeroTier overlay IPs, and reciprocal backup pairings.
domain: reference
criticality: critical
---

# Federation Site Matrix

This matrix defines the active nodes in the NetStack federation, their network overlay identifiers, and their reciprocal backup pairings. Update this file whenever a node is onboarded, decommissioned, or re-paired.

## Active Federation Nodes

| Site ID | Location / Label | Primary Role | Overlay IP (ZeroTier) | Ingress Method | Backup Target Peer | RTO Target | RPO Target |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `site-alpha` | Cedar Falls Node | Compute + TrueNAS ZFS | `10.147.17.10` | Cloudflare Tunnel | `site-bravo` | 4 Hours | 24 Hours |
| `site-bravo` | Winfield Node | Barn Datacenter / Storage | `10.147.17.20` | Cloudflare Tunnel | `site-alpha` | 8 Hours | 24 Hours |
| `site-charlie` | Cloud Witness VPS | External Monitor & DNS | `10.147.17.30` | Direct WireGuard / ZT | `N/A (Stateless)` | 1 Hour | N/A |

## Reciprocal Storage Quotas & Paths

| Source Site | Target Peer | Target ZFS Dataset / Path | Backup Tool | Retention Policy |
| :--- | :--- | :--- | :--- | :--- |
| `site-alpha` | `site-bravo` | `tank/federation-backups/alpha` | Restic (SFTP) | `7d / 4w / 12m` |
| `site-bravo` | `site-alpha` | `shpool/federation-backups/bravo` | Restic (SFTP) | `7d / 4w / 12m` |
