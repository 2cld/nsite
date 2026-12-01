---
title: Port & IP Registry
description: Canonical subnet allocations, ZeroTier overlay IP assignments, and standardized internal service ports across the NetStack federation.
domain: reference
criticality: high
---

# Port & IP Registry

This registry standardizes network addressing and port allocations across all NetStack nodes so firewall rules, Prometheus scrape configs, and AI-assisted diagnostics remain uniform.

## Network Subnets

| Network Plane | CIDR Block | Interface | Purpose |
| :--- | :--- | :--- | :--- |
| **ZeroTier Federation Overlay** | `10.147.17.0/24` | `zt+` | Encrypted east-west node communication, SSH, Restic SFTP, telemetry |
| **Site Alpha Local LAN** | `192.168.10.0/24` | `eth0` / `br0` | Local physical hardware, IPMI/BMC, and TrueNAS management |
| **Site Bravo Local LAN** | `192.168.20.0/24` | `eth0` / `br0` | Barn datacenter hardware, environmental sensors, and storage |
| **Docker Internal Bridge** | `172.28.0.0/16` | `docker0` | Isolated container-to-container application networks |

## Standardized Host Ports

| Port | Protocol | Bind Interface | Service | Access Policy |
| :--- | :--- | :--- | :--- | :--- |
| `22` | TCP | `zt+` (`10.147.17.x`) | OpenSSH / Restic SFTP | Restricted to admin keys & `backup-*` SFTP chroots |
| `80 / 443` | TCP | `127.0.0.1` / `docker0` | Local Reverse Proxy (Caddy / Traefik) | Accessed via `cloudflared` tunnel or ZeroTier IP |
| `9100` | TCP | `zt+` (`10.147.17.x`) | Prometheus `node_exporter` | Scraped over ZeroTier by peer monitoring node |
| `9993` | UDP | `0.0.0.0` | ZeroTier One P2P Transport | Direct UDP hole-punching for low-latency mesh links |
