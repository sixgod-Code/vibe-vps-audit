#!/usr/bin/env python3
import os
import sys
import re
import json
import stat
import socket
import shutil
import pathlib
import argparse
import datetime
import html
import subprocess
from dataclasses import dataclass, asdict


SEVERITIES = ("CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO")
STATUSES = ("PASS", "FAIL", "WARN", "SKIP")
CATEGORIES = {
    "A": "Network & Firewall",
    "B": "SSH Hardening",
    "C": "Docker Security",
    "D": "Secrets & Filesystem Hygiene",
    "E": "Reverse Proxy & TLS",
    "F": "Reliability & Cost Guardrails",
}
DANGEROUS_PORTS = {
    5432: "PostgreSQL", 3306: "MySQL/MariaDB", 6379: "Redis",
    27017: "MongoDB", 9200: "Elasticsearch", 2375: "Docker API",
    2376: "Docker TLS API", 5678: "Workflow/admin service",
    8080: "Admin/web service", 3000: "Development server",
    8000: "Development server", 9090: "Prometheus/admin service",
}


@dataclass
class Finding:
    id: str
    category: str
    title: str
    severity: str
    status: str
    detail: str
    remediation: str

    def __post_init__(self):
        if self.severity not in SEVERITIES:
            self.severity = "INFO"
        if self.status not in STATUSES:
            self.status = "WARN"


def run(cmd, timeout=8):
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           text=True, timeout=timeout, check=False)
        return p.returncode, p.stdout, p.stderr
    except (OSError, subprocess.TimeoutExpired):
        return 127, "", ""


def command_exists(name):
    return shutil.which(name) is not None


def parse_sshd_config(text):
    result = {}
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split(None, 1)
        if len(parts) == 2:
            result[parts[0].lower()] = parts[1].strip()
    return result


def classify_exposed_ports(text):
    exposed = []
    for line in text.splitlines():
        if not line.strip() or line.lower().startswith("netid"):
            continue
        m = re.search(r"(?:^|\s)((?:0\.0\.0\.0|\*|\[?::\]?)):(\d+)(?:\s|$)", line)
        if m:
            addr = m.group(1).strip("[]")
            port = int(m.group(2))
            exposed.append((addr, port, DANGEROUS_PORTS.get(port, "public service")))
    return exposed


def compute_score(findings):
    score = 100
    deductions = {"CRITICAL": 15, "HIGH": 8, "MEDIUM": 4, "LOW": 1, "INFO": 0}
    for f in findings:
        if f.status in ("FAIL", "WARN"):
            score -= deductions.get(f.severity, 0)
    score = max(0, min(100, score))
    grade = "A" if score >= 90 else "B" if score >= 80 else "C" if score >= 65 else "D" if score >= 50 else "F"
    return score, grade


def check_env_permissions(path):
    try:
        mode = os.stat(path).st_mode
        return not bool(mode & (stat.S_IRGRP | stat.S_IROTH))
    except OSError:
        return False


def finding(i, cat, title, sev, status, detail, remediation=""):
    return Finding(i, cat, title, sev, status, detail, remediation)


def systemctl_active(name):
    if not command_exists("systemctl"):
        return None
    rc, _, _ = run(["systemctl", "is-active", "--quiet", name])
    return rc == 0


def read_file(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def audit(args):
    fs = []
    add = fs.append
    linux = sys.platform.startswith("linux")

    if not linux:
        add(finding("A1", "A", "Linux platform", "INFO", "SKIP",
                    "This audit is running on a non-Linux platform.", ""))

    firewall = []
    for x in ("ufw", "nftables", "firewalld"):
        active = systemctl_active(x)
        if active:
            firewall.append(x)
    if firewall:
        add(finding("A1", "A", "Host firewall active", "HIGH", "PASS",
                    "Active firewall service(s): " + ", ".join(firewall), ""))
    elif linux:
        rc, out, _ = run(["ufw", "status"])
        if rc == 0 and "Status: active" in out:
            add(finding("A1", "A", "Host firewall active", "HIGH", "PASS",
                        "UFW reports active.", ""))
        else:
            add(finding("A1", "A", "Host firewall active", "HIGH", "FAIL",
                        "No active UFW, nftables, or firewalld service was detected.",
                        "sudo ufw default deny incoming && sudo ufw default allow outgoing && sudo ufw allow OpenSSH && sudo ufw enable"))
    else:
        add(finding("A1", "A", "Host firewall active", "HIGH", "SKIP", "Linux firewall checks unavailable.", ""))

    rc, out, _ = run(["ss", "-tulnp"])
    if rc == 0:
        exposed = classify_exposed_ports(out)
        bad = [x for x in exposed if x[1] in DANGEROUS_PORTS]
        add(finding("A2", "A", "Dangerous public ports", "CRITICAL", "FAIL" if bad else "PASS",
                    "Exposed: " + ", ".join("%s/%s" % (p, n) for _, p, n in bad) if bad else "No listed dangerous ports exposed publicly.",
                    "sudo ufw deny <PORT>; bind the service to 127.0.0.1 or a private network." if bad else ""))
        add(finding("A3", "A", "Public listening sockets", "MEDIUM", "WARN" if exposed else "PASS",
                    "Public listeners detected: " + ", ".join(str(p) for _, p, _ in exposed) if exposed else "No public listeners detected.",
                    "Review sudo ss -tulnp and restrict unnecessary listeners to 127.0.0.1."))
    else:
        add(finding("A2", "A", "Socket inspection", "INFO", "SKIP", "ss is unavailable.", "Install iproute2."))
        add(finding("A3", "A", "Public listening sockets", "INFO", "SKIP", "ss is unavailable.", "Install iproute2."))

    ipf = read_file("/proc/sys/net/ipv4/ip_forward")
    add(finding("A4", "A", "IPv4 forwarding", "MEDIUM", "WARN" if ipf.strip() == "1" else "PASS",
                "IPv4 forwarding is enabled." if ipf.strip() == "1" else "IPv4 forwarding is disabled.",
                "sudo sysctl -w net.ipv4.ip_forward=0; persist it in /etc/sysctl.d/99-hardening.conf."))

    ssh_paths = ["/etc/ssh/sshd_config"]
    try:
        ssh_paths += [str(p) for p in pathlib.Path("/etc/ssh/sshd_config.d").glob("*.conf")]
    except OSError:
        pass
    ssh = {}
    for p in ssh_paths:
        ssh.update(parse_sshd_config(read_file(p)))
    if ssh:
        checks = [
            ("B1", "PermitRootLogin", "no", "HIGH", "sudo sed -i 's/^#*PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config"),
            ("B2", "PasswordAuthentication", "no", "HIGH", "sudo sed -i 's/^#*PasswordAuthentication.*/PasswordAuthentication no/' /etc/ssh/sshd_config"),
            ("B3", "PubkeyAuthentication", "yes", "MEDIUM", "sudo sed -i 's/^#*PubkeyAuthentication.*/PubkeyAuthentication yes/' /etc/ssh/sshd_config"),
        ]
        for fid, key, expected, sev, cmd in checks:
            actual = ssh.get(key.lower(), "")
            ok = actual.lower() == expected
            add(finding(fid, "B", key, sev, "PASS" if ok else "FAIL",
                        "Configured as %s." % actual if actual else "Directive is not explicitly configured.",
                        cmd + " && sudo systemctl reload sshd" if not ok else ""))
        mat = ssh.get("maxauthtries", "")
        ok = mat.isdigit() and int(mat) <= 6
        add(finding("B4", "B", "MaxAuthTries", "MEDIUM", "PASS" if ok else "WARN",
                    "MaxAuthTries=%s." % mat if mat else "Not explicitly configured.",
                    "echo 'MaxAuthTries 6' | sudo tee /etc/ssh/sshd_config.d/01-hardening.conf && sudo systemctl reload sshd"))
    else:
        add(finding("B1", "B", "SSH configuration", "INFO", "SKIP", "sshd_config was not readable.", ""))

    guards = [x for x in ("fail2ban", "sshguard") if systemctl_active(x)]
    add(finding("B5", "B", "SSH brute-force protection", "HIGH", "PASS" if guards else "WARN",
                "Active: " + ", ".join(guards) if guards else "fail2ban/sshguard not active.",
                "sudo apt-get update && sudo apt-get install -y fail2ban && sudo systemctl enable --now fail2ban"))
    auth = os.path.expanduser("~/.ssh/authorized_keys")
    if os.path.exists(auth):
        ok = check_env_permissions(auth)
        add(finding("B6", "B", "authorized_keys permissions", "HIGH", "PASS" if ok else "FAIL",
                    oct(stat.S_IMODE(os.stat(auth).st_mode)), "chmod 600 ~/.ssh/authorized_keys"))
    else:
        add(finding("B6", "B", "authorized_keys permissions", "INFO", "SKIP", "No authorized_keys found for current user.", ""))

    docker = command_exists("docker")
    if not docker:
        for n, t in [("C1", "Docker installation"), ("C2", "Docker port bindings"), ("C3", "Privileged containers"),
                     ("C4", "Docker socket mounts"), ("C5", "Container memory limits"), ("C6", "Container root users"),
                     ("C7", "Mutable latest image tags")]:
            add(finding(n, "C", t, "INFO", "SKIP", "Docker is not installed or unavailable.", ""))
    else:
        rc, ids, _ = run(["docker", "ps", "-q"])
        containers = ids.split() if rc == 0 else []
        data = []
        for cid in containers:
            rc, out, _ = run(["docker", "inspect", cid])
            try:
                if rc == 0:
                    data.append(json.loads(out)[0])
            except (ValueError, IndexError, TypeError):
                pass
        ports = []
        privileged = []
        sockets = []
        unlimited = []
        roots = []
        latest = []
        for c in data:
            h = c.get("HostConfig", {})
            if h.get("Privileged"): privileged.append(c.get("Name", cid))
            if h.get("Memory", 0) == 0: unlimited.append(c.get("Name", "container"))
            mounts = h.get("Binds") or []
            if any("/var/run/docker.sock" in str(x) for x in mounts): sockets.append(c.get("Name", "container"))
            if c.get("Config", {}).get("User", "") in ("", "0", "root"): roots.append(c.get("Name", "container"))
            if ":latest" in c.get("Config", {}).get("Image", "") or ":" not in c.get("Config", {}).get("Image", ""): latest.append(c.get("Name", "container"))
            for p, vals in (h.get("PortBindings") or {}).items():
                for v in vals or []:
                    if v.get("HostIp", "0.0.0.0") in ("0.0.0.0", "::", ""): ports.append(p)
        items = [
            ("C1", "Docker port bindings", "HIGH", ports, "Bind published services to 127.0.0.1 in compose or Docker run."),
            ("C2", "Privileged containers", "CRITICAL", privileged, "Remove privileged: true and use least-privilege capabilities."),
            ("C3", "Docker socket mounts", "CRITICAL", sockets, "Remove /var/run/docker.sock mounts unless strictly required."),
            ("C4", "Container memory limits", "MEDIUM", unlimited, "Set deploy.resources.limits.memory or --memory."),
            ("C5", "Containers running as root", "HIGH", roots, "Set a non-root USER in the image or compose user field."),
            ("C6", "Mutable latest image tags", "MEDIUM", latest, "Pin images to immutable version tags or digests."),
        ]
        for fid, title, sev, vals, rem in items:
            add(finding(fid, "C", title, sev, "FAIL" if vals else "PASS", ", ".join(map(str, vals)) if vals else "No issues detected.", rem))

    roots = args.root_dirs or ["/opt", "/srv", "/var/www", "/root", "/home"]
    envs = []
    try:
        for base in roots:
            if os.path.isdir(base):
                for p in pathlib.Path(base).glob("*"):
                    if p.is_file() and (p.name == ".env" or p.name.startswith(".env.")):
                        try:
                            if p.stat().st_mode & (stat.S_IRGRP | stat.S_IROTH):
                                envs.append(str(p))
                        except OSError:
                            pass
    except OSError:
        pass
    add(finding("D1", "D", "Readable environment files", "HIGH", "FAIL" if envs else "PASS",
                ", ".join(envs) if envs else "No group/world-readable .env files found.",
                "find /opt /srv /var/www /root /home -name '.env*' -type f -exec chmod go-rwx {} +"))
    web = [p for p in ("/var/www/html", "/usr/share/nginx/html") if os.path.isdir(p)]
    badweb = []
    for base in web:
        for name in (".env", ".git"):
            if os.path.exists(os.path.join(base, name)): badweb.append(os.path.join(base, name))
    add(finding("D2", "D", "Web-root secrets/repositories", "HIGH", "FAIL" if badweb else "PASS",
                ", ".join(badweb) if badweb else "No .env or .git in common web roots.",
                "sudo rm -rf /var/www/html/.git /var/www/html/.env"))
    keys = []
    for base in (os.path.expanduser("~/.ssh"), "/root/.ssh"):
        try:
            for p in pathlib.Path(base).glob("id_*"):
                if p.is_file() and "pub" not in p.name and not check_env_permissions(str(p)): keys.append(str(p))
        except OSError: pass
    add(finding("D3", "D", "Private SSH key permissions", "HIGH", "FAIL" if keys else "PASS",
                ", ".join(keys) if keys else "Private key permissions look restricted.",
                "chmod 600 ~/.ssh/id_*"))

    nginx = command_exists("nginx")
    caddy = command_exists("caddy")
    rc, ssout, _ = run(["ss", "-tulnp"])
    listening = ssout if rc == 0 else ""
    http80 = bool(re.search(r":80\s", listening))
    https443 = bool(re.search(r":443\s", listening))
    add(finding("E1", "E", "Reverse proxy detected", "INFO", "PASS" if nginx or caddy else "WARN",
                "Detected: " + ", ".join(x for x, ok in (("Nginx", nginx), ("Caddy", caddy)) if ok) if nginx or caddy else "No Nginx or Caddy binary detected.",
                "Install and configure a reverse proxy such as Nginx or Caddy."))
    add(finding("E2", "E", "HTTPS listener", "HIGH", "FAIL" if http80 and not https443 else "PASS",
                "Port 80 is open without port 443." if http80 and not https443 else "HTTPS listener is present or HTTP is closed.",
                "sudo certbot --nginx; redirect HTTP to HTTPS."))
    conf = ""
    for p in ("/etc/nginx/nginx.conf", "/etc/nginx/conf.d", "/etc/nginx/sites-enabled"):
        if os.path.isfile(p): conf += read_file(p)
        elif os.path.isdir(p):
            for q in pathlib.Path(p).glob("*"): conf += read_file(str(q))
    for fid, title, pattern, rem in [
        ("E3", "Nginx server tokens", r"server_tokens\s+off", "Add 'server_tokens off;' to the Nginx http block."),
        ("E4", "HSTS header", r"Strict-Transport-Security", "Add add_header Strict-Transport-Security 'max-age=31536000' always;"),
        ("E5", "Clickjacking header", r"X-Frame-Options", "Add add_header X-Frame-Options SAMEORIGIN always;"),
        ("E6", "Content sniffing header", r"X-Content-Type-Options", "Add add_header X-Content-Type-Options nosniff always;")]:
        add(finding(fid, "E", title, "LOW", "PASS" if re.search(pattern, conf, re.I) else "WARN",
                    "Directive/header detected." if re.search(pattern, conf, re.I) else "Directive/header not found.",
                    rem))

    try:
        du = shutil.disk_usage("/")
        pct = du.used * 100 / du.total
        add(finding("F1", "F", "Root disk usage", "HIGH" if pct >= 90 else "MEDIUM", "FAIL" if pct >= 80 else "PASS",
                    "%.1f%% used." % pct, "sudo du -xhd1 / | sort -h; remove unused images/logs and expand the disk."))
    except OSError:
        add(finding("F1", "F", "Root disk usage", "INFO", "SKIP", "Unable to inspect disk.", ""))
    mem = read_file("/proc/meminfo")
    total = int(re.search(r"MemTotal:\s+(\d+)", mem).group(1)) if re.search(r"MemTotal:\s+(\d+)", mem) else 0
    swap = int(re.search(r"SwapTotal:\s+(\d+)", mem).group(1)) if re.search(r"SwapTotal:\s+(\d+)", mem) else 0
    add(finding("F2", "F", "RAM and swap guardrail", "HIGH", "WARN" if total and total <= 4194304 and not swap else "PASS",
                "RAM %.1f GiB, swap %.1f GiB." % (total / 1048576, swap / 1048576),
                "sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile"))
    for fid, title, cmd, sev, rem in [
        ("F3", "Unattended security upgrades", "unattended-upgrades", "MEDIUM", "sudo apt-get install -y unattended-upgrades && sudo systemctl enable --now unattended-upgrades"),
        ("F4", "TCP BBR", "tcp_bbr", "LOW", "sudo modprobe tcp_bbr; echo 'net.core.default_qdisc=fq' | sudo tee /etc/sysctl.d/99-bbr.conf"),
        ("F5", "Failed systemd units", "systemctl", "HIGH", "sudo systemctl --failed"),
        ("F6", "Egress/bandwidth monitoring", "vnstat", "MEDIUM", "sudo apt-get install -y vnstat && sudo systemctl enable --now vnstat")]:
        if fid == "F3": ok = command_exists(cmd)
        elif fid == "F4": ok = cmd in read_file("/proc/modules")
        elif fid == "F5":
            rc, out, _ = run([cmd, "--failed", "--no-legend"])
            ok = rc == 0 and not out.strip()
        else: ok = command_exists(cmd)
        add(finding(fid, "F", title, sev, "PASS" if ok else "WARN",
                    "Detected/configured." if ok else "Not detected or requires review.", rem))
    return fs


def render_html(findings, score, grade):
    rows = []
    for f in findings:
        rows.append("<tr data-status='%s' data-severity='%s'><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td><pre>%s</pre></td></tr>" %
                    (f.status, f.severity, html.escape(CATEGORIES.get(f.category, f.category)),
                     html.escape(f.title), f.severity, f.status, html.escape(f.detail),
                     html.escape(f.remediation)))
    host = html.escape(socket.gethostname())
    return """<!doctype html><html><head><meta charset=utf-8><title>Vibe VPS Audit</title>
<style>body{background:#0d1117;color:#e6edf3;font:15px system-ui;margin:32px} .card{background:#161b22;padding:22px;border-radius:14px;margin-bottom:20px} h1{color:#58a6ff} .score{font-size:52px;font-weight:800} table{width:100%%;border-collapse:collapse}td,th{padding:12px;border-bottom:1px solid #30363d;text-align:left}pre{white-space:pre-wrap;color:#9cdcfe}.FAIL{color:#ff7b72}.WARN{color:#d29922}.PASS{color:#3fb950}select{padding:8px;background:#21262d;color:white}</style></head>
<body><div class=card><h1>Vibe VPS Audit</h1><div class=score>%d / 100 · Grade %s</div><p>%s · %s</p></div>
<div class=card><label>Filter <select onchange="f(this.value)"><option>ALL</option><option>FAIL</option><option>WARN</option><option>PASS</option><option>SKIP</option></select></label></div>
<table><tr><th>Category</th><th>Finding</th><th>Severity</th><th>Status</th><th>Detail</th><th>Remediation</th></tr>%s</table>
<script>function f(x){document.querySelectorAll('tr[data-status]').forEach(e=>e.style.display=x=='ALL'||e.dataset.status==x?'':'none')}</script></body></html>""" % (score, grade, host, datetime.datetime.now(datetime.timezone.utc).isoformat(), "".join(rows))


def main():
    ap = argparse.ArgumentParser(prog="vibe-vps-audit")
    ap.add_argument("--json")
    ap.add_argument("--html")
    ap.add_argument("--only-fail", action="store_true")
    ap.add_argument("--no-color", action="store_true")
    ap.add_argument("--ci", action="store_true")
    ap.add_argument("--root-dirs", nargs="+")
    ap.add_argument("--version", action="version", version="vibe-vps-audit 1.0.0")
    args = ap.parse_args()
    fs = audit(args)
    score, grade = compute_score(fs)
    report = {"timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "hostname": socket.gethostname(), "score": score, "grade": grade,
              "findings": [asdict(x) for x in fs]}
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f: json.dump(report, f, indent=2)
    if args.html:
        with open(args.html, "w", encoding="utf-8") as f: f.write(render_html(fs, score, grade))
    print("\nVIBE VPS AUDIT  |  SCORE %d/100  |  GRADE %s\n" % (score, grade))
    for key, name in CATEGORIES.items():
        print("[%s] %s" % (key, name))
        for x in fs:
            if x.category == key and (not args.only_fail or x.status in ("FAIL", "WARN")):
                print("  %-4s %-5s %-6s %s — %s" % (x.status, x.severity, x.id, x.title, x.detail))
                if x.remediation and x.status in ("FAIL", "WARN"): print("       FIX: %s" % x.remediation)
    if args.ci and any(x.status == "FAIL" and x.severity in ("CRITICAL", "HIGH") for x in fs):
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as exc:
        print("Audit error: %s" % exc, file=sys.stderr)
        sys.exit(1)
