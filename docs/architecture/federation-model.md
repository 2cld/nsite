---
title: Federation Model
description: Peer-to-peer trust boundaries, site roles, and reciprocal support agreements between NetStack nodes.
domain: architecture
criticality: high
---

# NetStack Federation Model

A **NetStack Federation** consists of two or more geographically distinct sites (nodes) interconnected over an encrypted overlay network. Each site maintains full local sovereignty while fulfilling reciprocal support obligations for its designated peer.

## Federation Topology

```mermaid
graph LR
    subgraph Site_A [Site Alpha - Primary Compute]
        A_Host[Bare-Metal Host]
        A_ZFS[(ZFS Primary Pool)]
        A_Mon[Telemetry Agent]
    end

    subgraph Site_B [Site Bravo - Peer Witness & Backup]
        B_Host[Bare-Metal Host]
        B_ZFS[(ZFS Backup Target)]
        B_Mon[Peer Watchdog]
    end

    A_ZFS -- "Encrypted Restic / ZFS Send (ZeroTier)" --> B_ZFS
    B_ZFS -- "Encrypted Restic / ZFS Send (ZeroTier)" --> A_ZFS
    A_Mon <--> |"Cross-Site Heartbeat & Alerting"| B_Mon
```

## Site Responsibilities

Every participating NetStack site must fulfill four baseline roles:

1. **Primary Workload Execution:** Host local containerized services, storage pools, and ingress tunnels independently without relying on peer availability for day-to-day uptime.
2. **Encrypted Backup Target:** Provide dedicated, quota-enforced ZFS datasets or Restic append-only repositories for peer site snapshots. Peer data is encrypted at the source before transit; the hosting peer holds zero decryption keys.
3. **External Health Witness:** Run continuous external probes against peer public endpoints (via Cloudflare) and internal overlay interfaces (via ZeroTier) to detect power loss, WAN outages, or silent service degradation.
4. **Cold / Glacial Media Rotation (Optional):** Maintain physical offline media (detached ZFS disks or LTO/cold drives) for air-gapped recovery against ransomware or catastrophic site failure.
