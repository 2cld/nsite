---
title: Federation Model & Edge Node Architecture
description: NetStack functional gateway hierarchy (ng, sg, cg, bg, dg), Edge Node topology diagram, and peer-to-peer reciprocal support model.
domain: architecture
criticality: critical
---

# Federation Model & NetStack Edge Node

A **NetStack Federation** connects geographically independent edge sites over an encrypted ZeroTier overlay mesh (`10.147.17.0/24`). Each site is organized around **functional gateway roles** rather than rigid static IP assignments, ensuring consistent operations whether a site uses operator-controlled DHCP (`cf`, `wf`) or ISP-controlled DHCP (`sl`).

## NetStack Edge Node Architecture

Every standard NetStack site implements a layered **Edge Node** pattern: WAN/overlay connectivity (`ng`) protects persistent state (`sg`), which feeds disposable compute (`cg`), backed by redundant peer gateways (`bg` / `*-bu`) and documented by the Document Gateway (`dg`).

```mermaid
flowchart TB
    WAN((Public WAN / ISP / Starlink)) --> NG
    ZT((ZeroTier Overlay Mesh<br/>10.147.17.0/24)) <--> NG

    subgraph Edge_Node [NetStack Edge Node — Functional Gateway Stack]
        direction TB
        NG["<b>Pillar 1: ng (Network Gateway)</b><br/>pfSense / MikroTik / cloudflared<br/><i>Priority 1: Connectivity & Routing</i>"]
        SG["<b>Pillar 2: sg (Storage Gateway)</b><br/>TrueNAS / ZFS / Synology / QNAP<br/><i>Priority 2: Persistent State & Memory</i>"]
        CG["<b>Pillar 3: cg (Compute Gateway)</b><br/>Proxmox / Docker / XCP-ng / Workstations<br/><i>Priority 3: Disposable Execution</i>"]

        subgraph Resilience [Redundancy & Control Plane]
            direction LR
            BG["<b>bg / *-bu</b><br/>Backup & Secondary Gateways<br/>(ng-bu, sg-bu, cg-bu)"]
            DG["<b>dg (Document Gateway)</b><br/>nsite.netstack.org & llms-full.txt<br/>(Human + AI Runbook Hub)"]
        end

        NG --> |"Routes & Tunnels"| SG
        NG --> |"Routes & Ingress"| CG
        SG <--> |"NFS / SMB / iSCSI / Bind Mounts"| CG
        SG <--> |"Local Snapshots & Failover"| BG
        DG -.-> |"Defines Rebuild Order"| NG
    end

    BG <--> |"Reciprocal Encrypted Sync<br/>(Restic / ZFS Send over ZT)"| PeerSite[(Peer Federation Site<br/>sg-bu / bg)]
```

## Functional Recovery Priority Hierarchy

Gateways are ranked by **blast radius and recovery dependency order**:

1. **Priority 1 — `ng` (Network Gateway):** *Connectivity first.* Without routing, DNS, firewall policy, and ZeroTier/Cloudflare tunnels, no other pillar can communicate or retrieve recovery state.
2. **Priority 2 — `sg` (Storage Gateway):** *Memory and state second.* Storage holds ZFS datasets, databases, and configuration backups. Because storage is institutional memory, any site can be rebuilt as long as `ng` and `sg` survive.
3. **Priority 3 — `cg` (Compute Gateway):** *Disposable execution third.* Hypervisors and container hosts (`Proxmox`, `Docker`, `XCP-ng`) are treated as replaceable compute. Once `ng` and `sg` are online, workloads can be hydrated onto any available hardware.
4. **Resilience Roles — `bg` & `*-bu` (Backup & Secondary Gateways):** Dedicated backup gateways (`bg`) and secondary failover nodes (`ng-bu`, `sg-bu`, `cg-bu`) provide local redundancy and host encrypted off-site backups for peer federation sites.
5. **Control Plane — `dg` (Document Gateway):** This knowledge base (`nsite.netstack.org`), serving both human operators and AI agents via `/llms.txt` and `/llms-full.txt`.

---
---

<!-- --comment block-- -->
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
