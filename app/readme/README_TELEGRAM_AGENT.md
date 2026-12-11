# Telegram ↔ Codex Agent (VPS, stage-only)

Operación remota del agente de código en el VPS Hostinger, **anclado a Staging**. Production no se despliega desde Telegram.

## Layout en el VPS

| Path | Rol |
|------|-----|
| `/opt/chalanpro` | Production (`main_deploy`) |
| `/opt/chalanpro-stage` | Staging runtime (`develop`) |
| `/opt/chalanpro-workspace` | Clon de trabajo del agente (`develop`) |
| `/opt/jobrhythm-agent` | Gateway Python + systemd + audit |

Usuario OS: `jragent` (sin grupo `docker`, sin write en prod/stage salvo vía `sudo` allowlisted).

## Seguridad

- Allowlist `TELEGRAM_ALLOWED_USER_IDS` en `/opt/jobrhythm-agent/config/agent.env`.
- Basic Auth en `*.stage.jobrhythm.net` (`/etc/nginx/stage.htpasswd`; secretos en `/root/.jobrhythm/`).
- Sudoers `/etc/sudoers.d/jragent-stage`: solo `deploy-staging.sh`, `staging-up.sh`, `staging-down.sh`, `stage-status.sh`.
- Swap 2G + `MemoryMax=256M` en el unit systemd.
- Deploy a prod: **humano** merge `develop` → `main_deploy` + `scripts/deploy-vps.sh`.

## Comandos Telegram

`/whoami` `/help` `/status` `/new` `/cancel` `/deploy_stage` `/stage_up` `/stage_down` + texto libre (Codex).

## Arranque

Ver runbook en `/opt/jobrhythm-agent/README.md`.

Deploy key pública del agente: `/root/.jobrhythm/jragent-deploy.pub` (añadir en GitHub con write limitado a `develop`).
