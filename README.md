# Vibe VPS Audit

**AI makes shipping a VPS app take 10 minutes—and accidentally exposing Postgres, Redis, `.env`, or Docker root takes 10 seconds.**

A zero-dependency, single-file Linux and Docker security & cost guardrail auditor for Vibe Coders shipping from Cursor, Bolt, Lovable, v0, or Replit to Vultr, Hetzner, DigitalOcean, Lightsail, and GCP.

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen)](#)
[![MIT License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Read-Only Safe](https://img.shields.io/badge/audit-read--only-success)](#)

## Quickstart

```bash
curl -fsSL https://raw.githubusercontent.com/sixgod-Code/vibe-vps-audit/main/vibe_audit.py | sudo python3 - --html audit-report.html
```

The audit is designed to inspect and report, not change your server. For production use, review the script before running it with elevated privileges and consider pinning a reviewed revision.

### Clone and run locally

```bash
git clone https://github.com/sixgod-Code/vibe-vps-audit.git
cd vibe-vps-audit
sudo python3 vibe_audit.py
sudo python3 vibe_audit.py --html audit-report.html
```

### Run in GitHub Actions

Use a **trusted, locked-down self-hosted runner** on the VPS you want to audit. Don’t expose a privileged runner to untrusted pull requests.

```yaml
name: VPS audit

on:
  workflow_dispatch:
  schedule:
    - cron: "17 6 * * 1"

jobs:
  audit:
    runs-on: self-hosted
    steps:
      - uses: actions/checkout@v4
      - name: Run read-only VPS audit
        run: sudo python3 vibe_audit.py --ci
```

## What an audit looks like

Illustrative example: findings depend on the host and its configuration. The audit reports issues; remediation is performed separately, then you can run it again.

```text
Vibe VPS Audit
Host: app-prod-01                      Checks: 31

Overall score: 48/100  Grade: F

  FAIL  Postgres is listening on a public interface (0.0.0.0:5432)
  FAIL  Redis is listening on a public interface (0.0.0.0:6379)
  FAIL  SSH password authentication is enabled
  FAIL  Docker container is running in privileged mode
  WARN  /srv/app/.env is readable by other users
  WARN  TLS certificate expires in 9 days
  WARN  Root filesystem is 86% full

After remediation and re-audit:

Overall score: 96/100  Grade: A
  PASS  No public Postgres or Redis listener detected
  PASS  SSH password authentication is disabled
  PASS  No privileged containers detected
  PASS  Sensitive files have restrictive permissions
  PASS  TLS certificate has more than 30 days remaining
```

## Coverage

Six practical categories, with checks spanning common VPS, Docker, deployment, and operating-cost risks. Exact checks depend on what’s installed and detectable on the host.

| Category | Example checks |
|---|---|
| **Network / Firewall** | Listening services and exposed ports; public Postgres and Redis listeners; firewall presence and status; unexpected or unnecessary public services |
| **SSH Hardening** | Root login configuration; password authentication; key-based authentication settings; risky SSH configuration options |
| **Docker Security** | Privileged containers; host network or PID namespace sharing; sensitive host-path mounts; Docker socket exposure; containers running as root |
| **Secrets Hygiene** | `.env` and other sensitive-file permissions; private-key file permissions; common secret patterns in scanned directories; world-readable sensitive files |
| **Reverse Proxy / TLS** | Reverse proxy presence; HTTPS and HTTP exposure; certificate validity and expiry; common TLS and proxy configuration risks |
| **Reliability & Cloud Cost Guardrails** | Disk and memory pressure; overloaded or unhealthy host signals; Docker restart and resource practices; unused Docker data that may consume disk; host-level right-sizing and capacity warnings |

**Cost scope:** cost guardrails are host-level signals and sizing hints—not cloud-provider billing or account inventory.

## CLI flags

| Flag | Purpose |
|---|---|
| `--html <file>` | Write an HTML report to the specified file |
| `--json` | Output the report as JSON |
| `--ci` | Run in CI-friendly mode |
| `--only-fail` | Show failed checks only |
| `--no-color` | Disable colored terminal output |
| `--root-dirs <paths>` | Set root directories to include when checking for secrets |
| `--version` | Print the tool version |

## 中文简介

**Vibe VPS Audit** 是一个零依赖、单文件的 Linux / Docker VPS 安全与成本风险审计工具。它帮助 Vibe Coders 检查防火墙、SSH、Docker、密钥文件、TLS，以及主机容量和成本相关风险。工具以只读审计为目标，生成报告，不替你修改服务器配置。

## Need Hands-On Production Hardening?

Prefer an experienced SRE to review the findings and help harden your production VPS? See [`docs/SRE_CONSULTING.md`](docs/SRE_CONSULTING.md) for a **24-hour, flat-fee audit and hardening engagement** by a 10-year SRE.

## Related open-source SRE repos

- [`sixgod-Code/selfhosted-ai-stack-hardening`](https://github.com/sixgod-Code/selfhosted-ai-stack-hardening)
- [`sixgod-Code/vps-singbox-proxy-architecture`](https://github.com/sixgod-Code/vps-singbox-proxy-architecture)

## License

MIT — see [`LICENSE`](LICENSE).