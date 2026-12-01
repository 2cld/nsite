---
title: Network Overlay & Ingress Pattern
description: Dual-plane networking architecture separating east-west ZeroTier overlay mesh traffic from north-south Cloudflare Tunnel public ingress.
domain: architecture
criticality: high
---

# Network Overlay & Ingress Pattern

NetStack isolates **north-south public ingress** from **east-west federation management** so nodes require zero inbound firewall port forwards on local WAN routers.

## Dual-Plane Traffic Architecture

```mermaid
graph TB
    Internet((Public Internet)) --> CF[Cloudflare Edge & Zero Trust]
    CF -- "Outbound QUIC/HTTP2 Tunnel" --> CFD[cloudflared Daemon]
    CFD --> LocalApps[Local Docker Services]
    end
```

```mermaid
graph TB
    subgraph Overlay_Plane [East-West ZeroTier Mesh - 10.147.17.0/24]
        SiteA[site-alpha: 10.147.17.10] <--> |"SSH / Restic SFTP / Telemetry"| SiteB[site-bravo: 10.147.17.20]
        SiteA <--> |"Health Probes"| SiteC[site-charlie: 10.147.17.30]
        SiteB <--> |"Health Probes"| SiteC
    end
```

## Control Plane Rules

* **East-West Federation Plane (ZeroTier):** All administrative SSH access, Restic SFTP backup transfers, ZFS replication streams, and Prometheus/Uptime probes travel exclusively over the encrypted ZeroTier virtual interface (`zt+`).
* **North-South Public Ingress (Cloudflare Tunnel):** External web applications and public webhooks are exposed strictly via outbound `cloudflared` tunnels, protected by Cloudflare Access policies where authentication is required.
* **Host Firewall Baseline:** Every NetStack host configures `ufw` (or `nftables`) to deny all unsolicited inbound WAN traffic while permitting full federation ports only on the `zt+` interface.
