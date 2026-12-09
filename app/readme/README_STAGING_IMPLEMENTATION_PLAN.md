# Plan de implementación — Staging ligero JobRhythm

## Objetivo

Staging on-demand en `/opt/chalanpro-stage`, aislado de prod (`/opt/chalanpro`), Nginx compartido, Postgres/Redis propios, dominio `*.stage.jobrhythm.net`, deploy manual desde `develop`.

## Defaults

- On-demand (`staging-up` / `staging-down`) + `mem_limit`.
- Banner + noindex; Basic Auth preparado (comentado).
- Rama: **`develop`** (prod sigue en `main_deploy`).
- Datos: tenant demo sintético (no copia live de prod en fase 1).
- Email: `EMAIL_BACKEND=console`; Stripe test.

## Arquitectura

- Compose: `docker-compose.staging.yml`, project `-p chalanpro_stage`.
- Red externa `jr_proxy`: alias `stage_backend` para el Nginx de prod.
- Nginx: `nginx/staging.conf` montado como `05-staging.conf` **antes** del wildcard `*.jobrhythm.net`.
- Cert actual: HTTP-01 multi-SAN (`stage`, `api.stage`, `demo.stage`) en `/etc/letsencrypt/live/stage.jobrhythm.net/`. Wildcard DNS-01 (`*.stage`) cuando el token Hostinger API esté válido (`renew_stage_cert.sh --dns01`).
- Cron renovación aparte (día 2 del mes) + `scripts/renew_stage_cert.sh` (no toca renew de `jobrhythm.net`).

## Fases

1. Plantillas en Git (compose, nginx, scripts, examples, README).
2. DNS Hostinger + cert DNS-01.
3. Clone `/opt/chalanpro-stage` tracking `develop` + envs reales.
4. `jr_proxy` + recreate nginx prod (ventana corta) + reload.
5. `deploy-staging.sh` / `staging-up` + `migrate_schemas` + tenant `demo`.
6. Pruebas de aceptación (health prod/stage, Host isolation, down).

## Archivos clave

| Archivo | Rol |
|---------|-----|
| `docker-compose.staging.yml` | Stack stage |
| `nginx/staging.conf` | Server blocks stage |
| `scripts/deploy-staging.sh` | Deploy |
| `scripts/staging-up.sh` / `staging-down.sh` | On-demand |
| `scripts/renew_stage_cert.sh` | Cert stage |
| `envs/*.staging.example.env` | Plantillas |

## Riesgos

| Riesgo | Mitigación |
|--------|------------|
| OOM (sin swap) | mem_limit, on-demand, no build+PDF concurrente |
| Catch-all prod | bloques stage antes del wildcard; curl Host |
| Clash compose | `-p chalanpro_stage`, `container_name` `*_stage_*` |
| Corte nginx | recreate mínimo; reload; rollback include |

## Política de ramas

`AGENTS.md` actualiza el uso de `develop` como **fuente de Staging VPS** (ya no “solo histórica”). Prod permanece en `main_deploy`.
