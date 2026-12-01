---
title: Monitoring & Alerting
description: Cross-site reciprocal health checks, dead-man's-switch heartbeats, and alert routing across NetStack nodes.
domain: operations
criticality: high
---

# Monitoring & Alerting

Because a local monitoring server goes silent during a site-wide power or ISP outage, NetStack uses **reciprocal peer monitoring** paired with an external cloud witness (`site-charlie`).

## Three-Tier Probe Matrix

| Probe Type | Source Node | Target Node | Transport | Failure Condition |
| :--- | :--- | :--- | :--- | :--- |
| **Overlay Heartbeat** | `site-alpha` ↔ `site-bravo` | Peer ZeroTier IP (`10.147.17.x`) | ZeroTier Mesh ICMP / HTTP | Node offline or overlay tunnel dropped |
| **Public Ingress Check** | `site-charlie` (Cloud Witness) | `https://*.netstack.org` | Public HTTPS via Cloudflare | WAN outage, Cloudflare Tunnel down, or reverse proxy error |
| **Backup Dead-Man Switch** | Local Backup Cron | External Push Monitor (Healthchecks / Uptime Kuma) | Outbound HTTPS webhook | Nightly Restic/ZFS backup failed or stalled > 26 hours |

## Host Telemetry Exports

Each bare-metal host runs lightweight metrics collectors bound strictly to its ZeroTier IP address (`10.147.17.x`):

* **System & Hardware (`node_exporter` on `:9100`):** Tracks CPU load, RAM pressure, NVMe SMART wear, and ZFS pool health (`zpool status`).
* **Container Health (`cAdvisor` or Docker socket proxy):** Alerts when critical containers enter a restart loop or exit unexpectedly.
* **Out-of-Band Alerting:** Critical alerts route via webhook to push notifications (Pushover / ntfy / email) independent of self-hosted mail servers.
