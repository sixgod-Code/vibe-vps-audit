# Vibe VPS Audit

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen)](#)
[![MIT License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Read-Only Safe](https://img.shields.io/badge/audit-read--only-success)](#)

**专为用 Cursor / Bolt / Lovable / v0 / Replit 等 AI 工具写代码并部署到云主机（VPS）的新手打造的「只读安全体检脚本」**——不改服务器任何配置，10 秒扫出数据库裸奔、`.env` 权限太宽、Docker 绕过防火墙、SSH 密码暴破风险等 31 项（6 大维度）常见隐患，并生成直观的可视化 HTML 体检报告。

---

## 一、运行前须知

- **绝对只读，绝不乱改服务器：** 脚本只会读取系统配置和运行状态（如 `sshd_config`、`ss -tulnp`、`ufw status`、`docker inspect`、文件权限、磁盘/内存指标等），**不会修改防火墙、不会重启服务、不会删改任何文件**。唯一的写入动作是你主动指定 `--html` 或 `--json` 时，在当前目录导出报告文件。
- **零依赖，无需 `pip install`：** 仅依赖 Linux 服务器自带的 **Python 3.10+** 标准库，不需要装虚拟环境，也不会污染系统包。
- **为什么要加 `sudo`？** 因为查看 SSH 完整配置、监听端口对应的进程名（`ss -tulnp`）、防火墙状态（`ufw status`）以及 Docker 容器详情（`docker inspect`）需要 root 只读权限；不加 `sudo` 也能跑，但部分项目会因权限不足而被跳过或漏检。

---

## 二、小白 3 步完成服务器体检

### Step 1：SSH 登录你的 Linux 服务器

在本地电脑打开终端（Windows 打开 **PowerShell**，macOS 打开 **终端 Terminal**），登录你的 VPS（把 `root` 和 `your-vps-ip` 换成你的实际用户名和服务器公网 IP）：

```bash
ssh root@your-vps-ip
```

> 如果你的服务器使用的是非 root 用户（例如 `ubuntu`、`debian`），用 `ssh ubuntu@your-vps-ip` 登录即可，后续命令带 `sudo` 同样可以正常运行。

---

### Step 2：运行体检命令并导出报告

提供两种运行方式，**生产环境推荐方式 A**（先看代码再运行，最安心）：

#### 方式 A（推荐）：克隆仓库后运行

```bash
git clone https://github.com/sixgod-Code/vibe-vps-audit.git
cd vibe-vps-audit

# 先快速确认脚本内容（可选），再执行只读体检并导出 HTML + JSON 报告
sudo python3 vibe_audit.py --html audit-report.html --json audit-report.json
```

#### 方式 B：一行命令快速运行

```bash
curl -fsSL https://raw.githubusercontent.com/sixgod-Code/vibe-vps-audit/main/vibe_audit.py | sudo python3 - --html audit-report.html --json audit-report.json
```

运行完成后（通常 3–10 秒），终端会立即打印出 **总分（0–100）**、**安全等级（A–F）** 以及每一项的检查结果与修复参考命令，并在当前目录生成 `audit-report.html` 和 `audit-report.json`。

终端输出示例（实际结果取决于你的主机配置）：

```text
VIBE VPS AUDIT  |  SCORE 54/100  |  GRADE D

[A] Network & Firewall
  FAIL HIGH  A1     Host firewall active — No active UFW, nftables, or firewalld service was detected.
  FAIL CRITICAL A2  Dangerous public ports — Exposed: 5432/PostgreSQL, 6379/Redis
...
加固完成后重跑：
VIBE VPS AUDIT  |  SCORE 96/100  |  GRADE A
```

---

### Step 3：把 `audit-report.html` 下载回本地电脑用浏览器打开

**不要在服务器上折腾看 HTML**，直接用 `scp` 把报告下载到自己电脑桌面，双击即可用 Chrome / Edge / Safari 漂亮地查看！

打开你**本地电脑**的一个新终端窗口（不要在 SSH 会话里输这条命令）：

#### Windows（PowerShell）

```powershell
# 如果你是用方式 A（在 vibe-vps-audit 目录运行）
scp root@your-vps-ip:~/vibe-vps-audit/audit-report.html "$HOME\Desktop\audit-report.html"

# 如果你是用方式 B（在登录后的默认目录运行）
scp root@your-vps-ip:~/audit-report.html "$HOME\Desktop\audit-report.html"
```

#### macOS / Linux

```bash
# 方式 A
scp root@your-vps-ip:~/vibe-vps-audit/audit-report.html ~/Desktop/audit-report.html

# 方式 B
scp root@your-vps-ip:~/audit-report.html ~/Desktop/audit-report.html
```

> **提示：** 如果你的 SSH 端口不是默认的 `22`（比如 `2222`），在 `scp` 后面加上 `-P 2222`（注意是大写 `-P`）；如果使用私钥登录，加上 `-i ~/.ssh/你的私钥文件名`。

下载完成后，双击桌面的 `audit-report.html` 打开，在页面上方的 **Filter** 下拉菜单里选择 **`FAIL`**，优先把标红的高危项逐一修掉，再重跑一次体检看分数提升到 90+（Grade A）！

---

## 三、全部体检维度通俗解读

`vibe_audit.py` 会按 **A–F 六大维度**逐项扫描（Linux + Docker 环境共 **31 项**检查；未安装 Docker 时 C 类会自动标为 `SKIP`）：

| 维度 | 编号 | 检查内容 | 通俗解读（为什么重要） |
|---|---|---|---|
| **[A] 网络与防火墙** | `A1`–`A4` | 主机防火墙是否开启（UFW / nftables / firewalld）；高危端口是否暴露在 `0.0.0.0` / `::`（如 Postgres `5432`、MySQL `3306`、Redis `6379`、MongoDB `27017`、ES `9200`、Docker API `2375/2376`、开发端口 `3000/8000/8080`、管理端口 `5678/9090`）；公网监听套接字清单；IPv4 转发开关 | 防止数据库、后台面板和开发服务被全网扫描器秒连、拖库或加密勒索 |
| **[B] SSH 登录加固** | `B1`–`B6` | `PermitRootLogin no`；`PasswordAuthentication no`；`PubkeyAuthentication yes`；`MaxAuthTries <= 6`；是否启用 `fail2ban` / `sshguard`；`~/.ssh/authorized_keys` 权限 | 公网 VPS 每天会遭遇上千次密码撞库，关掉密码登录 + 启用防暴破能堵住最常见入侵口 |
| **[C] Docker 容器安全** | `C1`–`C6` | 容器端口是否直接映射公网（`0.0.0.0` / `::`）；是否开启 `privileged` 特权模式；是否挂载 `/var/run/docker.sock`；是否设置内存上限；是否以 `root` 运行容器；是否使用可变的 `:latest` 镜像标签 | **Docker 默认会绕过 UFW 防火墙**，且特权容器或挂载 `docker.sock` 一旦被攻破几乎等于直接交出宿主机 root |
| **[D] 密钥与文件权限** | `D1`–`D3` | 默认扫描 `/opt`、`/srv`、`/var/www`、`/root`、`/home` 下的 `.env` / `.env.*` 是否允许同组或其他用户读取；`/var/www/html` 或 `/usr/share/nginx/html` 下是否残留 `.env` / `.git`；SSH 私钥 `id_*` 权限 | 避免你的 OpenAI Key、数据库密码、支付密钥被低权限进程或浏览器直接下载走 |
| **[E] 反向代理与 HTTPS** | `E1`–`E6` | 是否安装 Nginx 或 Caddy；是否只开了 HTTP 80 没开 HTTPS 443；Nginx 是否隐藏版本号（`server_tokens off`）以及常见安全响应头（`Strict-Transport-Security`、`X-Frame-Options`、`X-Content-Type-Options`） | 防止明文传输泄露密码和 Cookie，减少点击劫持与指纹探测 |
| **[F] 稳定性与成本护栏** | `F1`–`F6` | 根分区磁盘使用率（≥80% 报警，≥90% 高危）；≤4 GiB 小内存机器是否配置了 Swap；自动安全更新（`unattended-upgrades`）；TCP BBR；异常失败的 systemd 服务；流量带宽监控（`vnstat`） | 小内存 VPS 没 Swap 很容易 OOM 崩溃；磁盘爆满会导致数据库损坏；没有流量监控可能被刷爆出站账单 |

### 评分与评级规则

- 满分 **100 分**，仅对状态为 `FAIL` 或 `WARN` 的项扣分（`PASS` 和 `SKIP` 不扣分）：
  - `CRITICAL`：扣 **15** 分
  - `HIGH`：扣 **8** 分
  - `MEDIUM`：扣 **4** 分
  - `LOW`：扣 **1** 分
  - `INFO`：扣 **0** 分
- 最终评级：**A**（≥90）· **B**（80–89）· **C**（65–79）· **D**（50–64）· **F**（<50）。

> **说明：** F 类的成本护栏基于主机本地信号（磁盘、内存/Swap、流量监控组件），不会访问或读取你的云厂商账单接口。

---

## 四、新手最容易中招的 5 大红灯项如何修复

> ⚠️ **修改任何防火墙或 SSH 配置前，务必保留一个当前已经登录成功的 SSH 窗口不要关闭**，用新窗口测试能正常登录后再退出旧窗口！

### 1. 数据库 / 缓存直接裸奔公网（`A2: Dangerous public ports`）

很多 AI 生成的部署配置默认让 PostgreSQL（`5432`）、MySQL（`3306`）、Redis（`6379`）监听在 `0.0.0.0`，全网都能连。

- **Docker Compose 写法：** 把端口从 `"5432:5432"` 改为仅监听本机回环地址：
  ```yaml
  ports:
    - "127.0.0.1:5432:5432"
  ```
  如果数据库只给同一 `docker-compose.yml` 里的后端容器用，**甚至可以直接删掉 `ports:`**，只走 Docker 内部网络最安全。
- **宿主机直接安装的服务：** 在对应配置文件中把监听地址改为 `127.0.0.1`（例如 Redis 的 `bind 127.0.0.1 ::1`），重启服务并用 `sudo ss -tulnp` 复核。

---

### 2. Docker 端口映射绕过防火墙 / 特权容器（`C1` / `C2` / `C3`）

- **`C1`（Docker 端口绑定到 `0.0.0.0`）：** 在 `docker-compose.yml` 中把所有后端服务端口改为 `127.0.0.1:宿主机端口:容器端口`（例如 `127.0.0.1:8080:8080`），对外统一由 Nginx 或 Caddy 在 `80/443` 反向代理。
- **`C2`（`privileged: true`）：** 删除 `privileged: true`，如确需特定内核能力再用 `cap_add` 最小化授权。
- **`C3`（挂载 `/var/run/docker.sock`）：** 非必要直接删除该挂载项；确需容器管理功能时应配合只读权限或专门的 socket proxy。

---

### 3. `.env` 权限太宽，或 `.env` / `.git` 遗留在网站根目录（`D1` / `D2`）

```bash
# 收紧 .env 文件权限，仅文件所有者可读写（600）
chmod 600 /你的项目目录/.env

# 批量收紧常见项目目录下的 .env* 权限（执行前请确认路径）
sudo find /opt /srv /var/www /root /home -maxdepth 2 -name '.env*' -type f -exec chmod 600 {} +

# 如果网站静态目录里不小心暴露了 .env 或 .git，立即移除或移出 Web 根目录
# 示例：sudo rm -rf /var/www/html/.git /var/www/html/.env
```

---

### 4. 服务器完全没有开启防火墙（`A1: Host firewall active`）

以 Ubuntu / Debian 的 `ufw` 为例，**切记先放行 SSH 端口再启用**：

```bash
sudo apt-get update && sudo apt-get install -y ufw
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow OpenSSH    # 如果你改过 SSH 端口，把 OpenSSH 换成你的实际端口，如 2222/tcp
sudo ufw allow 80/tcp     # 如果运行网站/反向代理
sudo ufw allow 443/tcp    # HTTPS
sudo ufw enable
sudo ufw status verbose
```

---

### 5. SSH 仍允许密码登录 / root 直接登录 / 无防暴破（`B1` / `B2` / `B5`）

**第一步：先确认你已经配置好 SSH 公钥登录，并且新开一个终端窗口不用输密码就能登上去！**

> ⚠️ **云镜像优先级避坑（必看）：** OpenSSH 采用 **first-match-wins（先匹配生效）** 规则，而现代 Debian / Ubuntu 云镜像在 `/etc/ssh/sshd_config.d/` 下常自带 `50-cloud-init.conf`（内含 `PasswordAuthentication yes`）。如果把加固文件命名为 `99-hardening.conf`，会被 `50-cloud-init.conf` 直接覆盖失效！因此**必须使用 `01-hardening.conf` 排在 `50` 之前**。

确认公钥免密正常后，写入高优先级加固配置、复核实际生效参数并安装 `fail2ban`：

```bash
# 写入高优先级独立加固配置（01-*.conf 排在 50-cloud-init.conf 之前，确保先匹配生效）
sudo tee /etc/ssh/sshd_config.d/01-hardening.conf << 'EOF'
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
PubkeyAuthentication yes
MaxAuthTries 6
EOF
sudo chmod 600 /etc/ssh/sshd_config.d/01-hardening.conf

# 先检查语法再平滑重载，防止配置写错导致 SSH 起不来
sudo sshd -t && (sudo systemctl reload ssh || sudo systemctl reload sshd)

# 强制用 sshd -T 复核最终生效策略（不要只凭肉眼看配置文件！）
sudo sshd -T | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|pubkeyauthentication|maxauthtries) '

# 安装并启动 fail2ban 防暴破
sudo apt-get update && sudo apt-get install -y fail2ban
sudo systemctl enable --now fail2ban
```

> 💡 **一键防锁死脚本：** 如果你想自动完成公钥存在性预检、旧配置备份、语法校验失败自动回滚与 `01-*.conf` 写入，可直接使用配套脚本 [`vps-singbox-proxy-architecture/scripts/ssh-pubkey-hardening.sh`](https://github.com/sixgod-Code/vps-singbox-proxy-architecture/blob/main/scripts/ssh-pubkey-hardening.sh)（支持仅用 `root` 公钥登录的 `PermitRootLogin prohibit-password` 模式，也支持指定普通 `sudo` 用户并 `PERMIT_ROOT_LOGIN=no`）。
>
> 如果你的 VPS 目前只有 `root` 账号、还没新建普通 `sudo` 用户，请**先创建普通用户并把 `~/.ssh/authorized_keys` 复制过去测试通过**，再去设置 `PermitRootLogin no`（或暂设为 `PermitRootLogin prohibit-password` 仅允许 root 公钥登录）！

---

## 五、常用命令行参数速查、退出码与定时巡检

### 命令行参数

| 参数 | 说明 | 示例 |
|---|---|---|
| `--html <文件>` | 导出可视化 HTML 体检报告（内置状态筛选） | `sudo python3 vibe_audit.py --html audit-report.html` |
| `--json <文件>` | 导出结构化 JSON 报告（方便二次处理或归档） | `sudo python3 vibe_audit.py --json audit-report.json` |
| `--only-fail` | 终端仅显示 `FAIL` 和 `WARN` 项，屏蔽通过项 | `sudo python3 vibe_audit.py --only-fail` |
| `--no-color` | 关闭终端彩色输出（适合写入纯文本日志） | `sudo python3 vibe_audit.py --no-color` |
| `--ci` | CI 门禁模式：只要存在 `CRITICAL` 或 `HIGH` 级别的 `FAIL` 就返回退出码 `2` | `sudo python3 vibe_audit.py --ci` |
| `--root-dirs <目录...>` | 自定义扫描 `.env` 权限的根目录列表（默认 `/opt /srv /var/www /root /home`） | `sudo python3 vibe_audit.py --root-dirs /srv /data/apps` |
| `--version` | 打印当前版本号（`vibe-vps-audit 1.0.0`） | `python3 vibe_audit.py --version` |

### 退出码（Exit Codes）

| 退出码 | 含义 |
|---|---|
| `0` | 体检正常完成（或开启 `--ci` 且未检出 `CRITICAL`/`HIGH` 级 `FAIL`） |
| `1` | 运行过程中出现意外异常（错误信息会打印到 stderr） |
| `2` | 开启 `--ci` 模式时，至少检出 1 项 `CRITICAL` 或 `HIGH` 级别的 `FAIL` |
| `130` | 用户通过 `Ctrl+C` 手动中断运行 |

### 进阶：搭配 GitHub Actions 自托管 Runner 每周自动巡检

仅建议在你自己的私有仓库、可信且锁定权限的 `self-hosted` Runner 上运行（切勿对公开 PR 暴露高权限 Runner）：

```yaml
name: VPS 每周安全巡检

on:
  workflow_dispatch:
  schedule:
    - cron: "17 6 * * 1"

jobs:
  audit:
    runs-on: self-hosted
    steps:
      - uses: actions/checkout@v4
      - name: 运行只读 VPS 安全体检
        run: sudo python3 vibe_audit.py --ci
```

---

## 六、常见小白问题 FAQ

**Q1：我在自己 Windows / macOS 电脑上直接运行 `python3 vibe_audit.py` 可以吗？**  
可以跑，但几乎所有 Linux 防火墙/系统项都会标为 `SKIP`——这个脚本是用来**在你的 Linux 云服务器（VPS）上**做体检的，请在 SSH 登录 VPS 之后运行。

**Q2：为什么扫描结果里 `C1`–`C6` 全是 `SKIP`？**  
说明这台服务器上没有安装 Docker（或当前环境下找不到 `docker` 命令），属于正常跳过，不会扣分。

**Q3：为什么我的 `.env` 文件就在项目子目录里，脚本却没扫出来？**  
默认 `D1` 会检查 `--root-dirs`（默认 `/opt`、`/srv`、`/var/www`、`/root`、`/home`）下的一级文件。如果你的项目放在更深目录（例如 `/srv/my-app/.env`），运行时显式传目录即可：
```bash
sudo python3 vibe_audit.py --root-dirs /srv/my-app /opt/other-app --html audit-report.html
```

**Q4：修完问题后怎么确认已经达标？**  
重新执行一次 `sudo python3 vibe_audit.py --html audit-report.html` 即可对比前后得分与红灯项数量。

---

## 相关开源 SRE 仓库与协议

- [`sixgod-Code/selfhosted-ai-stack-hardening`](https://github.com/sixgod-Code/selfhosted-ai-stack-hardening)
- [`sixgod-Code/vps-singbox-proxy-architecture`](https://github.com/sixgod-Code/vps-singbox-proxy-architecture)
- 需要一对一 24 小时生产 VPS 加固服务请见 [`docs/SRE_CONSULTING.md`](docs/SRE_CONSULTING.md)
- 开源协议：MIT License — 详见 [`LICENSE`](LICENSE)
