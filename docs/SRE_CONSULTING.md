# SRE Consulting by sixgod-Code

**Zero-bloat production hardening for Vibe Coders and small AI teams.**

Turn a fragile Vibe-Coded VPS or Docker deployment into a **locked-down, observable, recoverable, bill-capped production setup in 24–48 hours**—without forcing a Kubernetes migration, rewriting the application, or adding unnecessary tooling.

> **Primary outcome:** fewer security surprises, fewer midnight outages, and fewer unexpected cloud or AI API bills.

---

## 1. Positioning

### The problem

Many indie products and early AI startups are running on:

- A single VPS with Docker exposed directly to the internet
- SSH using weak or shared credentials
- Secrets committed to Git or embedded in Compose files
- No tested backups
- No memory, disk, uptime, or OOM alerts
- Unlimited cloud egress, AI API usage, or bandwidth spend
- CI/CD that deploys directly from an unprotected branch
- No clear recovery procedure when the server fails

The application may work, but production is not yet controlled.

### The sixgod-Code solution

A senior SRE reviews and hardens the existing setup with the smallest practical change set:

1. **Reduce attack surface**
2. **Protect SSH, Docker, TLS, and secrets**
3. **Add useful observability**
4. **Prevent runaway resource and cloud costs**
5. **Create recoverable backups**
6. **Document what changed and how to operate it**

The work is designed for founders who want practical production safety—not a large consulting engagement or an over-engineered platform.

### Why indie founders hire sixgod-Code

- **10 years of Senior SRE experience**
- Fixed scope and fixed price
- Delivery in **24–48 hours**
- No Kubernetes requirement
- No unnecessary vendor lock-in
- Written before/after evidence
- Changes are reversible where practical
- Clear exclusions instead of surprise invoices
- Security and cost controls designed around the current product stage

### Operating principle

> **Secure the current system, make failure visible, cap the blast radius, and leave the founder with a system they can understand.**

---

## 2. Productized Fixed-Scope Packages

## Tier 1 — Ship-Safe Express

### `$299 · 24-hour delivery`

For a working VPS or Docker deployment that needs a fast production safety pass.

### Included

#### 1. Full `vibe-vps-audit` report

Audit of the agreed server and deployment surface, including:

- OS and package posture
- Open ports and exposed services
- UFW or equivalent firewall rules
- SSH configuration
- Docker daemon and container exposure
- Running containers and restart behavior
- TLS and reverse proxy configuration
- Security headers
- Environment files and secret exposure risks
- Backup existence and destination
- Disk and memory pressure risks
- Basic deployment and rollback path

Deliverable includes prioritized findings:

- **Critical:** immediate exposure or likely data loss
- **High:** meaningful production or security risk
- **Medium:** reliability or maintainability concern
- **Low:** cleanup or future improvement

#### 2. UFW, SSH, and Docker loopback hardening

Typical changes include:

- Restricting inbound ports to the required minimum
- Enabling or correcting UFW rules
- Disabling unsafe SSH settings where compatible
- Enforcing key-based SSH where possible
- Restricting SSH access to an approved source range when practical
- Binding internal Docker services to loopback or private networks
- Removing accidental public port exposure
- Preserving founder access before applying lockout-sensitive changes

#### 3. TLS and reverse-proxy security

For the existing Caddy, Nginx, or equivalent setup:

- Verify HTTPS behavior and certificate renewal
- Redirect HTTP to HTTPS where appropriate
- Add practical security headers
- Remove unnecessary server-version disclosure
- Check proxy forwarding and timeout behavior
- Confirm the intended application routes remain functional

#### 4. Secrets cleanup

- Identify secrets in Git, Compose files, shell history, logs, or public configuration
- Move secrets to the agreed environment or secret-loading mechanism
- Recommend rotation for exposed credentials
- Remove secrets from tracked files where feasible
- Provide a list of credentials that should be rotated by the client

> Secret rotation may require client action, provider access, or application redeployment and is not assumed to be complete unless explicitly agreed.

#### 5. Automated encrypted backup script

A practical script for the agreed backup targets, such as:

- Database dumps
- Application configuration
- Selected persistent volumes
- Important deployment files

The script includes, where supported:

- Encryption before upload or storage
- Retention configuration
- Timestamped backup artifacts
- Exit-code handling
- Logging
- Cron or systemd timer scheduling
- A documented restore command or procedure

Backup storage fees and third-party backup accounts are paid by the client.

#### 6. Before/after proof

A concise PDF or HTML report containing:

- Scope and assumptions
- Before/after security findings
- Firewall and exposed-port evidence
- Configuration changes
- Backup test evidence
- Remaining risks
- Recommended next actions
- Client handover notes

### Not included

- Application feature development
- Full cloud migration
- Kubernetes or Terraform buildout
- Major database redesign
- 24/7 monitoring or on-call support
- Guaranteed protection against application-level vulnerabilities
- Incident response for an active breach unless separately agreed
- Unlimited follow-up changes

---

## Tier 2 — Production-Ready AI Stack

### `$599 · 48-hour delivery`

For a small AI product that needs stronger runtime controls, alerts, CI/CD hygiene, and cost protection.

### Includes everything in Tier 1, plus:

#### 1. Docker Compose resource and OOM limits

For agreed services:

- CPU limits or reservations
- Memory limits and reservations
- Restart policies
- Health checks where supported
- Log rotation
- Safer volume and network definitions
- Clear behavior when a service exceeds its memory budget

Limits are tuned from available server capacity and observed workload where metrics exist. They are not a substitute for application profiling.

#### 2. Uptime and host-health alerts

Configure lightweight monitoring for agreed endpoints and host signals:

- Public uptime checks
- HTTP status and response failure alerts
- Disk usage thresholds
- Memory pressure
- Container exit or restart activity
- Optional certificate expiry warnings

Alerts are delivered through an agreed channel such as email, Telegram, Slack, Discord, or a monitoring provider.

Monitoring provider fees, if any, are paid by the client.

#### 3. Cloud billing and egress circuit-breaker

Implement practical controls to reduce runaway spend from:

- Cloud bandwidth and egress
- AI API usage
- Excessive log ingestion
- Repeated jobs or failed retry loops
- Unexpected instance or storage growth

Possible controls include:

- Budget alerts
- Provider billing thresholds
- API spend limits where supported
- Usage quotas
- Rate limits
- Daily or monthly usage checks
- Egress warnings
- Automated non-destructive shutdown or disable actions when explicitly approved

> Cloud provider capabilities vary. A “circuit-breaker” can reduce or stop known spend paths, but no provider control can guarantee zero charges or prevent every billing category.

#### 4. GitHub Actions CI/CD hardening

For the agreed repository and deployment workflow:

- Pin or constrain risky actions where practical
- Remove unnecessary broad permissions
- Use least-privilege `GITHUB_TOKEN` permissions
- Protect production deployment branches
- Separate build and deploy credentials
- Review secret handling
- Add basic validation before deployment
- Avoid exposing secrets in logs
- Add deployment failure visibility
- Document rollback or previous-image recovery

Where supported, deployments use environment protection and manual approval for production.

### Not included

Everything excluded from Tier 1, plus:

- Rebuilding the entire CI/CD platform
- Multi-region or zero-downtime architecture
- Formal compliance certification
- Full observability platform migration
- Guaranteed savings or guaranteed prevention of all cloud charges
- Unlimited monitoring destinations or alert customization

---

## Tier 3 — Lightweight SRE Guard

### `$199/month`

For teams that want a small, recurring production safety layer without a full managed SRE contract.

### Monthly included work

#### 1. Security patch audit

- Review OS and critical package updates
- Identify urgent container or dependency patch needs
- Review exposed ports and SSH posture
- Flag high-risk configuration drift

Patches are applied only with the client’s approval or under a separately documented maintenance authorization.

#### 2. Backup restore drill

- Select one agreed backup
- Verify integrity and readability
- Restore to a temporary location or agreed test target
- Record the result and any recovery blockers

A production restore is not performed without explicit authorization.

#### 3. Cost anomaly review

Review agreed cost signals, such as:

- Cloud billing changes
- Egress spikes
- AI API usage
- Storage growth
- Log volume
- Unusual compute consumption

The service provides detection and recommended actions, not a guarantee that the provider will reverse charges.

#### 4. Priority incident response

Includes priority handling for production incidents during the agreed support window:

- Acknowledge the report
- Triage the likely failure domain
- Recommend or apply agreed corrective actions
- Provide a short incident summary

This is **not 24/7 on-call** unless a separate written agreement defines coverage, response times, and pricing.

### Tier 3 assumptions

- One production environment
- One primary cloud account or VPS
- One agreed application stack
- Reasonable access is available
- Monthly work is limited to the included review and drill
- Feature work and major migrations are separately quoted

---

## 3. Delivery Workflow

### Step 1 — Qualify

Confirm:

- What is running?
- Where is it running?
- What is currently broken or risky?
- What must not change?
- Which package matches the scope?
- Who can approve changes and receive alerts?

### Step 2 — Scope confirmation

Before access is granted, document:

- Target host, repository, domain, and services
- Included package
- Explicit exclusions
- Maintenance window
- Backup expectations
- Rollback expectations
- Communication channel
- Approval contact

### Step 3 — Safe access

Use temporary, least-privilege access whenever possible:

- Dedicated named SSH user
- SSH key authentication
- `sudo` only where required
- Time-limited cloud role or token
- GitHub environment or repository access limited to the agreed scope
- No root password sent through chat

### Step 4 — Baseline and backup

Before changing production:

- Capture current configuration
- Record running containers and ports
- Confirm a usable rollback path
- Take or verify a backup
- Record current health and resource state

### Step 5 — Implement in small batches

Changes are applied in an order that preserves access:

1. Baseline
2. Backup
3. Network and SSH changes
4. Reverse proxy and TLS
5. Secrets cleanup
6. Runtime limits
7. Monitoring and cost controls
8. CI/CD changes
9. Validation

### Step 6 — Validate and hand over

Validation includes:

- Application health
- HTTPS and expected routes
- SSH access
- Firewall behavior
- Container restart behavior
- Backup creation
- Alert delivery
- Resource limit behavior where testable
- CI/CD workflow behavior where included

---

## 4. Client Acquisition Templates

## Upwork / Contra Proposal

**Under 180 words**

Hi [Name] — I help indie founders turn fragile VPS/Docker deployments into safer, observable production systems without adding Kubernetes or unnecessary tooling.

I can complete this as a fixed-scope hardening engagement in [24/48] hours.

My process is proof-first:

- Run a `vibe-vps-audit` for exposed ports, SSH, Docker, TLS, secrets, backups, and resource risks
- Apply the agreed hardening changes
- Add encrypted backups and practical alerting where included
- Review billing/egress controls for AI and bandwidth runaway risk
- Deliver before/after evidence plus a clear handover report

Relevant work is organized around `vibe-vps-audit` and `selfhosted-ai-stack-hardening`, focused on small Docker and self-hosted AI deployments.

For your stack, I would first confirm the VPS provider, Docker Compose setup, domains, database, current backup status, and acceptable maintenance window. I use named least-privilege access and never need a root password sent in chat.

Fixed price: $[299/$599].  
I can start [date] and deliver by [date].

Would you like a short scope confirmation before granting access?

---

## X / Twitter / Reddit / Indie Hackers Launch Post

### Title options

- Your Docker app is live. Is it actually production-safe?
- I’m offering 24–48 hour VPS hardening for indie founders
- Ship your AI MVP without leaving your VPS wide open
- A small production safety pass for Vibe-Coded products

### Post template

Your AI MVP is live—but is your VPS protected from:

- Public Docker ports
- Weak SSH access
- Missing backups
- Disk-full outages
- Container OOM crashes
- Exposed `.env` secrets
- Unbounded AI API or cloud egress bills?

I’m opening a small number of fixed-price SRE hardening slots through sixgod-Code.

In 24–48 hours, I can audit and harden an existing VPS/Docker deployment, add encrypted backups, improve TLS and SSH posture, add practical alerts, and document the before/after state.

Packages:

- **Ship-Safe Express — $299**
- **Production-Ready AI Stack — $599**
- **Lightweight SRE Guard — $199/month**

No Kubernetes migration. No bloated platform rebuild. Just focused production hardening with a clear handover.

The audit is based on `vibe-vps-audit` and `selfhosted-ai-stack-hardening`.

Reply with **AUDIT** or DM me your stack, provider, and biggest production concern. Please do not send credentials publicly.

---

## 5. Intake Questionnaire

Ask these questions before accepting access or starting work.

### Product and environment

1. What does the product do, and is it currently serving real users?
2. What is the production domain or endpoint?
3. Which cloud provider, VPS provider, region, and operating system are used?
4. Is there one production server or multiple environments?
5. What services run on the server?
6. Are Docker Compose, Kubernetes, systemd, or another deployment method used?
7. Which database, object storage, queues, and third-party APIs are involved?
8. What is the current monthly infrastructure and AI API budget?

### Reliability and security

9. What is the most concerning current failure mode?
10. Have there been outages, data loss, suspicious access, or unexpected bills?
11. Where are secrets currently stored?
12. When was the last successful backup and restore test?
13. Which ports and domains must remain publicly accessible?
14. Who should receive uptime, security, and cost alerts?
15. What maintenance window and rollback constraints apply?

### Access and approvals

16. Who is authorized to approve production changes?
17. Can you create a temporary named SSH user with a client-provided public key?
18. Can you provide time-limited cloud, GitHub, monitoring, or billing access?
19. Which changes require explicit approval before execution?
20. What is the preferred communication channel for urgent issues?

---

## 6. Safe Access Requirements

### Preferred SSH access

The client should create a dedicated user such as `sre-sixgod`:

```bash
sudo adduser --disabled-password --gecos "" sre-sixgod
sudo usermod -aG docker sre-sixgod
sudo mkdir -p /home/sre-sixgod/.ssh
sudo chmod 700 /home/sre-sixgod/.ssh
sudo touch /home/sre-sixgod/.ssh/authorized_keys
sudo chmod 600 /home/sre-sixgod/.ssh/authorized_keys
sudo chown -R sre-sixgod:sre-sixgod /home/sre-sixgod/.ssh
```

The client should add the consultant’s public key to `authorized_keys` and provide:

- Hostname or IP
- SSH port
- Username
- Required `sudo` expectations
- Maintenance window
- Emergency contact

Use an expiring key or remove the key immediately after delivery.

### Never request or accept

- Root passwords over chat
- Shared personal accounts
- Long-lived unrestricted cloud keys
- Production database passwords pasted into tickets
- Full GitHub organization ownership when repository-level access is sufficient
- Credentials copied into screenshots or public issue threads

### Recommended access controls

- Named user per operator
- SSH keys only
- MFA on cloud, GitHub, billing, and monitoring accounts
- Short-lived tokens
- Read-only access for discovery and billing review where possible
- Temporary elevated access only during the approved maintenance window
- Access revocation recorded in the handover

---

## 7. 15-Point Pre-Delivery Client Handover Checklist

The delivery is complete only when the following are checked or explicitly marked not applicable.

- [ ] 1. Scope, exclusions, assumptions, and changed systems are documented.
- [ ] 2. The client confirms the production domain and expected application behavior.
- [ ] 3. SSH access works for the client’s normal operator account.
- [ ] 4. Root login and password-based SSH settings are reviewed and documented.
- [ ] 5. Firewall rules are recorded, and required public ports are reachable.
- [ ] 6. Unnecessary Docker port exposure is removed or explicitly accepted as a risk.
- [ ] 7. HTTPS works, certificates renew correctly, and expected routes respond.
- [ ] 8. Security headers and reverse-proxy behavior are documented.
- [ ] 9. Secrets found during review are listed, removed where feasible, and marked for rotation.
- [ ] 10. A backup was created successfully and its location, encryption, and retention are documented.
- [ ] 11. At least one restore procedure was verified or the restore limitation is clearly stated.
- [ ] 12. Containers have appropriate restart, health-check, log, and resource settings where included.
- [ ] 13. Uptime, disk, memory, OOM, and cost alerts are tested where included.
- [ ] 14. CI/CD permissions, deployment secrets, branch protection, and rollback steps are documented where included.
- [ ] 15. Temporary access, tokens, keys, and elevated permissions are removed or handed back securely.

### Final handover package

Provide the client with:

- PDF or HTML before/after report
- Current configuration summary
- Backup and restore instructions
- Alert destinations and thresholds
- Deployment and rollback instructions
- List of credentials requiring rotation
- Remaining risks and out-of-scope recommendations
- Access revocation instructions
- Suggested next maintenance date

---

## 8. Scope Boundaries and Change Control

### Included work is limited to

- The named environment
- The named host, repository, domain, and services
- The package-specific tasks
- The agreed maintenance window
- The stated number of review and validation cycles

### A change request is required for

- Additional servers, regions, or accounts
- Application code changes
- Database migrations or repairs
- Major CI/CD redesign
- Incident response for an active compromise
- Data recovery beyond the agreed backup drill
- New monitoring or notification integrations
- Cloud migration or infrastructure-as-code conversion
- Work outside the agreed maintenance window
- Ongoing support beyond Tier 3

### Change request format

```text
Requested change:
Reason:
Affected systems:
Expected risk:
Estimated additional fee:
New delivery date:
Client approval:
```

No material out-of-scope work should begin without written approval.

---

## 9. Risk, Warranty, and Liability Notes

Use a written statement in the proposal or service agreement. Adapt it to the applicable jurisdiction and obtain legal advice when needed.

> The service is a best-effort infrastructure review and hardening engagement, not a guarantee of security, uptime, recovery, or zero cloud charges. The client remains responsible for application code, data classification, provider accounts, credential rotation, backups retained by the client, business continuity decisions, and approval of production changes.
>
> Changes are made only within the agreed scope and access window. The client must maintain an independent backup and must not rely on the consultant as the sole recovery mechanism. The consultant is not responsible for outages, data loss, provider failures, third-party API behavior, previously existing defects, undocumented dependencies, or consequences caused by inaccurate information or unauthorized client changes.
>
> Any liability limitation, warranty disclaimer, payment term, and service-level commitment must be stated in the signed agreement and should be reviewed for enforceability in the relevant jurisdiction.

---

# 中文执行备忘｜接单与交付 Playbook

## 1. 收款方式

- **Stripe：** 适合直接客户；付款链接中明确套餐、交付时间、范围与不包含项。
- **Wise：** 适合国际 B2B 客户；收款前发送 invoice，并保存付款记录。
- **Upwork：** 必须使用平台合同和里程碑，不要在平台外收取同一项目款项。
- **建议：** Tier 1/Tier 2 全额预付后排期；Tier 3 月初预付；未付款不开始生产环境操作。
- 在报价中写清：币种、税费承担方、退款条件、延期原因和额外工作费率。

## 2. 范围保护

- 先发一页 Scope Confirmation，再要服务器权限。
- 明确写出：服务器数量、域名、仓库、服务、交付时间、验证方式和排除项。
- 发现额外问题时先记录，不要顺手无限修复。
- 任何新增需求都使用 Change Request，获得书面确认后再做。
- 不承诺“绝对安全”“零宕机”“零账单”或“百分百恢复”。
- 变更前做快照、备份或配置留档；高风险操作先说明回滚方案。
- 客户不提供必要权限或信息导致延期，应记录为 client dependency。

## 3. 安全接入

- 只接受命名 SSH 用户和公钥，不接受聊天中的 root 密码。
- 优先临时账号、短期 Token、最小权限和 MFA。
- 不把客户密钥、数据库密码、`.env` 内容放入 Git、截图或公共聊天。
- 交付后删除 SSH key、Token 和临时权限，并在报告中确认。
- Billing 权限优先只读；执行自动关停前必须获得明确授权。

## 4. 零责任风险声明

建议在合同中写明：

> 本服务是有限范围的基础设施审计与加固，不保证绝对安全、持续可用、数据一定可恢复或云账单为零。客户负责应用代码、数据、账户、凭证轮换、独立备份、业务连续性和生产变更审批。由于云厂商、第三方 API、既有缺陷、客户提供的信息不准确或客户后续操作造成的损失，不属于本服务承诺范围。责任上限、保修排除、付款和争议条款应写入正式协议，并根据适用法律审阅。

## 5. 交付记录

每个项目至少保存：

- 付款和合同记录
- Scope Confirmation
- 变更前状态
- 变更记录
- 验证结果
- 备份/恢复证据
- 待客户处理的凭证轮换清单
- 临时权限撤销记录
- 最终 PDF/HTML 报告

> 目标不是把系统做得复杂，而是让客户知道：现在暴露了什么、如何恢复、如何发现异常、如何限制损失，以及下一步该做什么。