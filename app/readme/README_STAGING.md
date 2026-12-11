# Staging JobRhythm (VPS)

Entorno **ligero** y aislado en el mismo VPS de producción.

| | Production | Staging |
|--|------------|---------|
| Path | `/opt/chalanpro` | `/opt/chalanpro-stage` |
| Rama | `main_deploy` | `develop` |
| Compose | `docker-compose.yml` | `docker-compose.staging.yml` (`-p chalanpro_stage`) |
| Dominios | `*.jobrhythm.net` | `stage` / `api.stage` / `*.stage.jobrhythm.net` |
| Daphne | ×2 | ×1 + `mem_limit` |

## Comandos rápidos

```bash
# Arrancar / parar (on-demand)
sudo /opt/chalanpro-stage/scripts/staging-up.sh
sudo /opt/chalanpro-stage/scripts/staging-down.sh

# Deploy desde develop
sudo /opt/chalanpro-stage/scripts/deploy-staging.sh
# Opciones: --no-pull --no-build --no-migrate
```

## Requisitos

1. DNS `A` para `stage.jobrhythm.net`, `api.stage.jobrhythm.net` y wildcard `*.stage.jobrhythm.net`.
2. Cert TLS: hoy **HTTP-01** (SANs `stage`, `api.stage`, `demo.stage`) vía `certbot` / cron mensual. Wildcard DNS-01 (`*.stage`) requiere `HOSTINGER_API_TOKEN` válido: `sudo -E /opt/chalanpro/scripts/renew_stage_cert.sh --dns01`.
3. Envs reales (no git): `envs/backend.staging.env`, `envs/postgres.staging.env` (copiar desde `*.example.env`).
4. Red Docker `jr_proxy`; Nginx prod monta `nginx/staging.conf` y el dist de stage.
5. Tras el primer `up`: `setup_public_domains --domains api.stage.jobrhythm.net stage.jobrhythm.net` y tenant demo (`create_tenant --schema_name=demo --domain-domain=demo.stage.jobrhythm.net …`).

## Seguridad

- Banner STAGING + `X-Robots-Tag: noindex`.
- Basic Auth **activo** en `nginx/staging.conf` (`/etc/nginx/stage.htpasswd`; credenciales en `/root/.jobrhythm/stage-basic-auth.txt`).
- `/api/health/` en `api.stage` queda sin Basic Auth (probes).
- Stripe **test** / SMTP compartido con cuidado; `SECRET_KEY` distinto de prod.
- No compartir DB, Redis, media ni volúmenes con prod.

## Agente Telegram ↔ Codex

Workspace del agente: `/opt/chalanpro-workspace` (no el tree de stage). Gateway: `/opt/jobrhythm-agent`. Ver [README_TELEGRAM_AGENT.md](./README_TELEGRAM_AGENT.md).

## Rollback

```bash
sudo /opt/chalanpro-stage/scripts/staging-down.sh
# Quitar include stage del compose nginx si hace falta, luego:
cd /opt/chalanpro && docker compose exec nginx nginx -t && docker compose exec nginx nginx -s reload
```

Detalle de diseño e implementación: [README_STAGING_IMPLEMENTATION_PLAN.md](./README_STAGING_IMPLEMENTATION_PLAN.md).
