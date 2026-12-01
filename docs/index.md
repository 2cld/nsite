---
title: NetStack Overview
description: Executive overview of the NetStack federated IT infrastructure pattern, reciprocal site support, and AI indexing endpoints.
domain: overview
criticality: high
---

# NetStack Federation Pattern

**NetStack** is a standardized IT infrastructure pattern for operating, monitoring, and maintaining independent **federation sites** that supply reciprocal monitoring, encrypted off-site backups, and failover compute to one another.

## Core Design Principles

* **Autonomous Yet Reciprocal:** Each federation site operates independently on local bare-metal hardware while acting as an encrypted storage and telemetry witness for at least one peer site.
* **Three-Layer State Separation:** Every node strictly isolates **Bare-Metal Runtime** (disposable OS), **Service Definitions** (Git-versioned Docker Compose / systemd), and **Persistent Data State** (ZFS datasets & Restic repositories).
* **Dual-Audience Documentation:** Every runbook is structured for rapid human operator execution and direct semantic ingestion by AI tools.

## AI & Semantic Indexing Endpoints

When deploying this repository via GitHub Pages, two machine-optimized index files are published automatically at the site root:

* **`/llms.txt`**: Lightweight table of contents with canonical URLs and one-line summaries for agentic navigation.
* **`/llms-full.txt`**: Complete, frontmatter-stripped Markdown bundle of the entire repository, formatted for single-file upload into **Google NotebookLM**.
