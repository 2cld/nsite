---
title: Backup Topology & State Separation
description: Three-layer infrastructure separation model and point-in-time backup pipelines using ZFS and Restic.
domain: architecture
criticality: critical
---

# Backup Topology & State Separation

NetStack enforces **idempotent bare-metal disaster recovery (BMDR)** by dividing every host into three independent layers. Separating compute from state guarantees that any node can be rebuilt from scratch onto replacement hardware without manual state reconstruction.

## Three-Layer Architecture

| Layer | Contents | Source of Truth | Recovery Mechanism |
| :--- | :--- | :--- | :--- |
| **Layer 1: Bare-Metal Runtime** | Base Linux OS (Ubuntu/Debian), Docker Engine, ZFS utilities, ZeroTier, `cloudflared` | Automated bootstrap script / cloud-init | Reinstall OS and run idempotent bootstrap script |
| **Layer 2: Service Definitions** | `docker-compose.yml`, systemd units, reverse proxy rules, `.env.example` | Private Git repository (Gitea / GitHub) | `git clone` configuration repo and start containers |
| **Layer 3: Persistent Data State** | Databases (PostgreSQL dumps), application volumes, media, secrets vault | Local ZFS snapshots + Peer Restic repos | Restore ZFS dataset or run `restic restore` from peer |

## Backup Tier Cadence

* **Tier 1 — Local ZFS Snapshots (Hourly):** Instantaneous copy-on-write snapshots on the local host for rapid rollback of accidental file deletion or bad container migrations.
* **Tier 2 — Peer Off-Site Sync (Nightly):** Encrypted `restic backup` (or `zfs send | zfs recv` over SSH) pushed across the ZeroTier mesh to the designated peer federation site.
* **Tier 3 — Glacial Air-Gapped Export (Quarterly):** Full encrypted export written to offline physical drives stored off-site for catastrophic recovery.
