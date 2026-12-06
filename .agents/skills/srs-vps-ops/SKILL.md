---
name: srs-vps-ops
description: >-
  Connect to, inspect, deploy updates to, and troubleshoot the SRS presentation and
  companion VPS (167.104.219.72 / https://srs.anfou.space). Use whenever editing the
  mobile companion UI, FastAPI WebSocket backend, Nginx routes, or checking live server
  logs, firewall, or health.
---

# SRS Presentation VPS Operations

Use this skill to interact with and deploy updates to the Ubuntu 24.04 VPS hosting the Shock Response Spectrum (SRS) presentation (`https://srs.anfou.space`).

## Credentials & Local Config

- Connection credentials (`VPS_HOST`, `VPS_USER`, `VPS_PASSWORD`, `SRS_PRESENTER_KEY`) are stored locally in the gitignored file [`.env`](./.env) (`167.104.219.72`, user `root`).
- **Never** commit `.env` or copy its password/secret keys into tracked Markdown or source files.
- Helper CLI: [scripts/vps.py](./scripts/vps.py) automatically authenticates via SSH key or the username/password in `.env`.

## Server Layout & Services

| Component | Location / Value | Notes |
|---|---|---|
| **Web Root & Backend** | `/opt/srs-presentation` | Contains `presentation/` and `backend/` |
| **Python Venv** | `/opt/srs-presentation/.venv` | FastAPI + `uvicorn[standard]` |
| **Systemd Service** | `srs-companion.service` | Single-worker Uvicorn on `127.0.0.1:8001` (`--workers 1`) |
| **Service Env** | `/etc/srs-companion.env` | Holds `SRS_PRESENTER_KEY` |
| **Nginx Site** | `/etc/nginx/sites-available/srs-presentation` | Serves static files + proxies `/ws`, `/api/`, `/health` |
| **Deck Access Lock** | `/etc/nginx/sites-available/srs-presentation` | Redirects `/` (`302`) to `/mobile` and blocks `/index.html`, `/assets/videos/*`, `/assets/additional/*`, `main.js`, `style.css` (`403`) unless `?presenter=` or `srs_deck_auth` cookie is present |
| **Security Headers** | `/etc/nginx/snippets/srs-security-headers.conf` | `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `HSTS` |
| **TLS Certificate** | `/etc/letsencrypt/live/srs.anfou.space/` | Managed by Certbot (`certbot.timer` auto-renew) |
| **Firewall & Intrusion** | `ufw` + `fail2ban` | Rate-limited `22/tcp`, open `80/tcp`, `443/tcp`; `sshd` jail active |

## Common Workflows

Run all commands from the repository root via `uv run --with paramiko`:

1. **Check server health, services, firewall, and disk/RAM:**
   ```powershell
   uv run --with paramiko python .agents/skills/srs-vps-ops/scripts/vps.py status
   ```

2. **Deploy companion UI or backend code changes (`backend/main.py`, `mobile.html`, `mobile.css`, `mobile.js`, `main.js`, `index.html`):**
   ```powershell
   uv run --with paramiko python .agents/skills/srs-vps-ops/scripts/vps.py deploy-companion
   ```
   *(Uploads only changed app/HTML/CSS/JS files without re-sending the 30 MB video archive, restarts `srs-companion`, reloads Nginx, and checks `/health`.)*

3. **Deploy everything including updated MP4 videos:**
   ```powershell
   uv run --with paramiko python .agents/skills/srs-vps-ops/scripts/vps.py deploy-all
   ```

4. **Inspect live service & Nginx error logs:**
   ```powershell
   uv run --with paramiko python .agents/skills/srs-vps-ops/scripts/vps.py logs 50
   ```

5. **Run an arbitrary command or edit Nginx/systemd on the VPS:**
   ```powershell
   uv run --with paramiko python .agents/skills/srs-vps-ops/scripts/vps.py exec "systemctl status srs-companion --no-pager"
   ```

6. **Restart services without uploading files:**
   ```powershell
   uv run --with paramiko python .agents/skills/srs-vps-ops/scripts/vps.py restart
   ```

## Post-Deploy Verification Checklist

After any backend, companion, or Nginx change, verify:
1. `https://srs.anfou.space/health` returns `200` with `"slidesLoaded": 26`.
2. `https://srs.anfou.space/mobile` returns `200`.
3. `https://srs.anfou.space/` without the secret redirects (`302`) to `/mobile`, while `/index.html`, `/assets/videos/*`, and `/assets/additional/*` return `403`.
4. `https://srs.anfou.space/?presenter=<SRS_PRESENTER_KEY>` returns `200` and sets the `srs_deck_auth` cookie.
5. `wss://srs.anfou.space/ws?role=audience` completes the WebSocket handshake and receives `STATE_SYNC`.
