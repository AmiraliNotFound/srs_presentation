"""Helper CLI for managing and deploying updates to the SRS VPS (srs.anfou.space)."""
from __future__ import annotations

import argparse
import os
import sys
import tarfile
import tempfile
from pathlib import Path

import paramiko

SKILL_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = SKILL_DIR.parent.parent.parent
ENV_FILE = SKILL_DIR / ".env"

COMPANION_FILES = [
    "backend/main.py",
    "backend/companion_content.py",
    "backend/companion_db.py",
    "backend/student_roster.py",
    "backend/requirements.txt",
    "presentation/mobile.html",
    "presentation/css/mobile.css",
    "presentation/js/mobile.js",
    "presentation/manage.html",
    "presentation/css/manage.css",
    "presentation/js/manage.js",
    "presentation/remote.html",
    "presentation/css/remote.css",
    "presentation/js/remote.js",
    "presentation/explorer.html",
    "presentation/assets/docs/SRS_Theory_Cheatsheet.pdf",
    "presentation/assets/docs/Case_Study_1_Helicopter_Drop_Box.pdf",
    "presentation/assets/docs/Case_Study_2_Overhead_Crane_Derailment.pdf",
    "presentation/assets/docs/Case_Study_3_Municipal_Water_Tower_Blast.pdf",
    "presentation/css/style.css",
    "presentation/css/part3_theme.css",
    "presentation/js/main.js",
    "presentation/index.html",
]


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


def connect_ssh(cfg: dict[str, str]) -> paramiko.SSHClient:
    host = cfg["VPS_HOST"]
    port = int(cfg.get("VPS_PORT", "22"))
    user = cfg.get("VPS_USER", "root")
    password = cfg.get("VPS_PASSWORD")

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        # Try key auth first if available, then fall back to configured password
        client.connect(host, port=port, username=user, password=password, timeout=15)
    except Exception:
        client.connect(
            host,
            port=port,
            username=user,
            password=password,
            timeout=15,
            look_for_keys=False,
            allow_agent=False,
        )
    return client


def run_remote(client: paramiko.SSHClient, cmd: str) -> int:
    _, stdout, stderr = client.exec_command(cmd)
    out = stdout.read().decode("utf-8", errors="replace")
    err = stderr.read().decode("utf-8", errors="replace")
    rc = stdout.channel.recv_exit_status()
    if out:
        print(out, end="" if out.endswith("\n") else "\n")
    if err:
        print(err, file=sys.stderr, end="" if err.endswith("\n") else "\n")
    return rc


def build_tarball(paths: list[Path], out_file: Path) -> None:
    with tarfile.open(out_file, "w:gz") as tf:
        for p in paths:
            if p.is_file() and "__pycache__" not in p.parts:
                rel = p.relative_to(REPO_ROOT).as_posix()
                tf.add(p, arcname=rel)


def cmd_deploy(cfg: dict[str, str], full: bool) -> int:
    remote_dir = cfg.get("VPS_REMOTE_DIR", "/opt/srs-presentation")
    domain = cfg.get("VPS_DOMAIN", "srs.anfou.space")

    if full:
        files = sorted(
            p
            for folder in ["presentation", "backend"]
            for p in (REPO_ROOT / folder).rglob("*")
            if p.is_file()
            and "__pycache__" not in p.parts
            and not p.relative_to(REPO_ROOT).as_posix().startswith("backend/data/")
            and (p.parent.name != "additional" or p.name.startswith("clip_"))
        )
    else:
        files = [REPO_ROOT / rel for rel in COMPANION_FILES if (REPO_ROOT / rel).exists()]

    with tempfile.TemporaryDirectory() as td:
        tar_path = Path(td) / "update.tar.gz"
        build_tarball(files, tar_path)
        size_mb = tar_path.stat().st_size / (1024 * 1024)
        print(f"Uploading {len(files)} file(s) ({size_mb:.2f} MB) to {cfg['VPS_HOST']}...")

        client = connect_ssh(cfg)
        try:
            sftp = client.open_sftp()
            remote_tar = "/tmp/srs_update.tar.gz"
            sftp.put(str(tar_path), remote_tar)
            sftp.close()

            rc = run_remote(
                client,
                f"set -e && tar -xzf {remote_tar} -C {remote_dir} && rm -f {remote_tar} "
                f"&& chmod -R a+rX {remote_dir} "
                f"&& systemctl restart srs-companion.service && systemctl reload nginx "
                f"&& sleep 1 && curl -fsS https://{domain}/health && echo ''",
            )
            return rc
        finally:
            client.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="SRS VPS management helper")
    sub = parser.add_subparsers(dest="action", required=True)

    sub.add_parser("status", help="Show service, firewall, resource, and health status")
    sub.add_parser("restart", help="Restart srs-companion and reload nginx")
    sub.add_parser("deploy-companion", help="Deploy backend + mobile companion + HTML/JS updates")
    sub.add_parser("deploy-all", help="Deploy full presentation/ + backend/ bundle including MP4s")

    p_logs = sub.add_parser("logs", help="View recent companion and Nginx logs")
    p_logs.add_argument("lines", nargs="?", type=int, default=40)

    p_exec = sub.add_parser("exec", help="Execute a shell command on the VPS")
    p_exec.add_argument("command", help="Remote bash command")

    args = parser.parse_args()
    cfg = load_env()
    if not cfg.get("VPS_HOST"):
        print(f"Missing {ENV_FILE}", file=sys.stderr)
        return 1

    if args.action == "deploy-companion":
        return cmd_deploy(cfg, full=False)
    if args.action == "deploy-all":
        return cmd_deploy(cfg, full=True)

    client = connect_ssh(cfg)
    try:
        domain = cfg.get("VPS_DOMAIN", "srs.anfou.space")
        if args.action == "status":
            return run_remote(
                client,
                "systemctl is-active srs-companion nginx fail2ban unattended-upgrades; "
                "echo '--- UFW ---'; ufw status; "
                "echo '--- FAIL2BAN ---'; fail2ban-client status sshd; "
                "echo '--- RESOURCES ---'; free -h; df -h /; "
                f"echo '--- HEALTH ---'; curl -fsS https://{domain}/health; echo ''",
            )
        if args.action == "restart":
            return run_remote(
                client,
                f"systemctl restart srs-companion.service && nginx -t && systemctl reload nginx && curl -fsS https://{domain}/health && echo ''",
            )
        if args.action == "logs":
            n = args.lines
            return run_remote(
                client,
                f"echo '=== srs-companion ==='; journalctl -u srs-companion -n {n} --no-pager; "
                f"echo '=== nginx error.log ==='; tail -n {n} /var/log/nginx/error.log 2>/dev/null || true",
            )
        if args.action == "exec":
            return run_remote(client, args.command)
    finally:
        client.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
