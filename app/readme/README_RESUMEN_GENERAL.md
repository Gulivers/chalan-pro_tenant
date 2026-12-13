# Chalan-Pro - Documentación General del Sistema

## 📑 Índice

- [📋 Resumen Ejecutivo](#-resumen-ejecutivo)
- [1. Arquitectura del Servidor](#1-arquitectura-del-servidor)
  - [1.1 Diagrama de Contenedores y Servicios](#11-diagrama-de-contenedores-y-servicios)
  - [1.2 Descripción de Servicios](#12-descripción-de-servicios)
  - [1.3 Flujo de Peticiones](#13-flujo-de-peticiones)
  - [1.4 Salud de contenedores y Better Stack Uptime](#14-salud-de-contenedores-y-better-stack-uptime)
    - [Escalabilidad y mejoras pendientes](./README_ESCALABILIDAD_MEJORAS.md) (backlog P0–P3 por tipo)
- [2. Estructura General del Proyecto](#2-estructura-general-del-proyecto)
  - [2.1 Diagrama de Estructura de Archivos](#21-diagrama-de-estructura-de-archivos)
  - [2.2 Descripción de Archivos Clave](#22-descripción-de-archivos-clave)
    - [Backend (Django)](#backend-django)
    - [Frontend (Vue.js)](#frontend-vuejs)
    - [Infraestructura](#infraestructura)
  - [2.3 Backend - Exception Handler y Protección de Datos Relacionales](#23-backend---exception-handler-y-protección-de-datos-relacionales)
  - [2.4 Autenticación JWT (appauth)](#24-autenticación-jwt-appauth)
- [2.1 Flujo del Proceso de Creación de Tenant](#21-flujo-del-proceso-de-creación-de-tenant)
  - [2.1.1 Diagrama de Flujo](#211-diagrama-de-flujo)
  - [2.1.2 Puntos Clave del Flujo](#212-puntos-clave-del-flujo)
- [2.2 Configuraciones para Dominio, Tenant y DNS](#22-configuraciones-para-dominio-tenant-y-dns)
  - [2.2.1 Configuración de DNS en Hostinger](#221-configuración-de-dns-en-hostinger)
  - [2.2.2 Configuración de Certificados SSL](#222-configuración-de-certificados-ssl)
    - [2.2.2.1 Renovación wildcard automática (API DNS Hostinger)](#2221-renovación-wildcard-automática-api-dns-hostinger)
  - [2.2.3 Configuración de Tenant en Django](#223-configuración-de-tenant-en-django)
  - [2.2.4 Estructura de Dominios en Base de Datos](#224-estructura-de-dominios-en-base-de-datos)
- [3. Comandos Rápidos - PostgreSQL en Docker](#3-comandos-rápidos---postgresql-en-docker)
  - [3.1 Conexión a PostgreSQL](#31-conexión-a-postgresql)
  - [3.2 Consultas Útiles](#32-consultas-útiles)
  - [3.3 Backup y Restauración](#33-backup-y-restauración)
  - [3.4 Gestión de Tenants](#34-gestión-de-tenants)
- [4. Cómo Desplegar Cambios](#4-cómo-desplegar-cambios)
  - [4.1 Desplegar Cambios en el Backend](#41-desplegar-cambios-en-el-backend)
  - [4.2 Desplegar Cambios en el Frontend](#42-desplegar-cambios-en-el-frontend)
  - [4.3 Desplegar Cambios en Ambos (Backend + Frontend)](#43-desplegar-cambios-en-ambos-backend--frontend)
  - [4.4 Desplegar Solo Landing (sin backend)](#44-desplegar-solo-landing-sin-backend)
- [4.1 Estructura de Branches de Git](#41-estructura-de-branches-de-git)
  - [4.1.1 Branches Actuales](#411-branches-actuales)
  - [4.1.2 Actualizar Branch Main con Últimos Cambios](#412-actualizar-branch-main-con-últimos-cambios)
  - [4.1.3 Verificar Estado del Repositorio](#413-verificar-estado-del-repositorio)
  - [4.1.4 Workflow Recomendado](#414-workflow-recomendado)
- [4.2 Staging ligero (mismo VPS)](#42-staging-ligero-mismo-vps)
- [Agente Telegram ↔ Codex](./README_TELEGRAM_AGENT.md) (VPS, stage-only)
- [5. Host y Credenciales PostgreSQL](#5-host-y-credenciales-postgresql)
  - [5.1 Información de Conexión](#51-información-de-conexión)
  - [5.2 Conexión desde el Servidor](#52-conexión-desde-el-servidor)
  - [5.3 Conexión Externa (desde otra máquina)](#53-conexión-externa-desde-otra-máquina)
  - [5.4 Conexión desde pgAdmin](#54-conexión-desde-pgadmin)
- [6. Seguridad del Servidor](#6-seguridad-del-servidor)
  - [6.1 Estado Actual de Seguridad](#61-estado-actual-de-seguridad)
  - [6.2 Mejoras Recomendadas](#62-mejoras-recomendadas)
    - [🔴 Prioridad Alta](#-prioridad-alta)
    - [🟡 Prioridad Media](#-prioridad-media)
    - [🟢 Prioridad Baja](#-prioridad-baja)
  - [6.3 Configuración Actual de Headers de Seguridad](#63-configuración-actual-de-headers-de-seguridad)
  - [6.4 Checklist de Seguridad](#64-checklist-de-seguridad)
  - [6.5 Remediación de seguridad — Onboarding público](#65-remediación-de-seguridad--onboarding-público)
  - [6.6 Política de secretos en documentación](#66-política-de-secretos-en-documentación)
- [7. URLs del Sistema](#7-urls-del-sistema)
  - [7.1 URLs de Producción](#71-urls-de-producción)
  - [7.2 Credenciales de Acceso](#72-credenciales-de-acceso)
- [8. Comandos Útiles Adicionales](#8-comandos-útiles-adicionales)
  - [8.1 Gestión de Contenedores](#81-gestión-de-contenedores)
  - [8.2 Django Management](#82-django-management)
  - [8.3 Certificados SSL](#83-certificados-ssl)
- [9. Inventory Master Data Setup](#9-inventory-master-data-setup)
  - [9.1 Resumen de la Implementación](#91-resumen-de-la-implementación)
  - [9.2 Componentes del Sistema](#92-componentes-del-sistema)
  - [9.3 Flujo de Uso](#93-flujo-de-uso)
  - [9.4 Comandos de Gestión](#94-comandos-de-gestión)
    - [9.4.1 Configuración DocumentType: creates_serialized_items](#941-configuración-documenttype-creates_serialized_items)
    - [9.4.2 JobRhythm Assistant: intenciones analíticas en DocumentType](#942-jobrhythm-assistant-intenciones-analíticas-en-documenttype)
    - [9.4.3 Document Status workflows por tipo](#943-document-status-workflows-por-tipo)
  - [9.5 Generar el Fixture JSON de Datos Maestros](#95-generar-el-fixture-json-de-datos-maestros)
  - [9.6 Workflow: Serialized Items e Inventory Transfers](#96-workflow-serialized-items-e-inventory-transfers)
  - [9.7 Cálculo dinámico de precios en líneas de documento](#97-precios-lineas-documento)
- [10. Billing (Stripe SaaS — appbilling)](#10-billing-stripe-saas--appbilling)
  - [10.1 Arquitectura y schema](#101-arquitectura-y-schema)
  - [10.2 Modelos y planes](#102-modelos-y-planes)
  - [10.3 Endpoints API](#103-endpoints-api)
  - [10.4 Trial, acceso y límites de cuadrillas](#104-trial-acceso-y-límites-de-cuadrillas)
  - [10.5 Variables de entorno Stripe](#105-variables-de-entorno-stripe)
  - [10.6 Comandos de gestión](#106-comandos-de-gestión)
  - [10.7 Frontend y despliegue](#107-frontend-y-despliegue)
  - [10.8 Django admin: solo schema public](#108-django-admin-solo-schema-public)
- [12. Troubleshooting](#12-troubleshooting)
- [13. Contacto y Soporte](#13-contacto-y-soporte)

---

## 📋 Resumen Ejecutivo

Sistema multi-tenant Django con frontend Vue.js desplegado en VPS Hostinger con Ubuntu 24.04 LTS. La plataforma permite la creación dinámica de tenants mediante un proceso de onboarding, donde cada tenant obtiene su propio subdominio y schema de base de datos aislado. La API se autentica con **Simple JWT tenant-bound** (`appauth`; ver [§2.4](#24-autenticación-jwt-appauth)).

**VPS (Hostinger):** IP y acceso SSH → panel **hPanel → VPS** (no documentar en este repositorio).  
**Dominio Base (actual):** `jobrhythm.net`  
**Landing:** `getjobrhythm.com`  
**Legacy (solo 301, sin app):** `jobrithm.net`, `getjobrithm.com`, `chalanpro.net`, `chalanpro.com`  
**Repositorio Git:** `https://github.com/Gulivers/chalan-pro_tenant.git`

---

## 1. Arquitectura del Servidor

### 1.1 Diagrama de Contenedores y Servicios

Horizontal scaling del API: Nginx hace round-robin a **2 réplicas Daphne** (`--scale backend=2`). Misma DB/media; Redis comparte Channels y jobs PDF async.

```
┌─────────────────────────────────────────────────────────────────┐
│                        INTERNET                                 │
└───────────────────────────┬─────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
   ┌────▼────┐        ┌─────▼─────┐      ┌─────▼─────┐
   │  DNS    │        │   DNS     │      │   DNS     │
   │  @ / www│        │   api     │      │   *.      │
   │jobrhythm│        │jobrhythm  │      │jobrhythm  │
   │  .net   │        │  .net     │      │  .net     │
   └────┬────┘        └─────┬─────┘      └─────┬─────┘
        │                   │                   │
        └───────────────────┼───────────────────┘
                            │
                    ┌───────▼────────┐
                    │   NGINX        │
                    │  (Puerto 80/443)│
                    │  Reverse Proxy │
                    │  SSL + LB      │
                    └───────┬────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
   ┌────▼────┐     ┌────────▼────────┐   ┌─────▼─────┐
   │ Frontend│     │  Backend ×2     │   │ PostgreSQL│
   │ Vue.js  │     │  Daphne ASGI    │   │    15     │
   │  Build  │     │  backend-1/2    │   │  :5432    │
   │  Static │     │  :8000 (int.)   │   │           │
   └─────────┘     └────────┬────────┘   └─────┬─────┘
                            │                   │
                     ┌──────▼──────┐            │
                     │    Redis    │            │
                     │ Channels +  │            │
                     │ PDF jobs    │            │
                     │  :6379      │            │
                     └──────┬──────┘            │
                            │                   │
                    ┌───────▼───────────────────▼───────┐
                    │      Docker Network               │
                    │    (chalanpro_network)            │
                    └───────────────────────────────────┘
                            │
                    ┌───────▼────────┐
                    │   pgAdmin      │
                    │ 127.0.0.1:5050 │
                    │   (túnel SSH)  │
                    └────────────────┘
```

### 1.2 Descripción de Servicios

| Servicio       | Contenedor                         | Puerto         | Descripción                                                              |
| -------------- | ---------------------------------- | -------------- | ------------------------------------------------------------------------ |
| **Nginx**      | `chalanpro_nginx`                  | 80, 443        | Reverse proxy, SSL/TLS, LB; healthcheck interno `GET /healthz`           |
| **Backend**    | `chalanpro-backend-1`, `-2` (scale)| 8000 (interno) | API Django + WS; 2× Daphne; healthcheck `GET /api/health/`               |
| **Redis**      | `chalanpro_redis`                  | 6379 (interno) | Channel layer + estado de jobs PDF async (`REDIS_URL`)                   |
| **Frontend**   | `chalanpro_frontend`               | -              | Build de Vue.js; estáticos servidos por Nginx                            |
| **PostgreSQL** | `chalanpro_postgres`               | 5432           | Base de datos multi-tenant con schemas aislados (única para ambos backends) |
| **pgAdmin**    | `chalanpro_pgadmin`                | 127.0.0.1:5050 | PostgreSQL web; solo localhost del VPS (túnel SSH)                       |

### 1.3 Flujo de Peticiones

1. **Frontend (`jobrhythm.net` / `www`):**
   - Cliente → Nginx (443) → Archivos estáticos Vue.js
   - `/api/*` → Nginx → `backend-1` o `backend-2` (:8000)

2. **API/Admin (`api.jobrhythm.net`):**
   - Cliente → Nginx (443) → una de las réplicas Daphne
   - Rutas: `/api/*`, `/admin/*`

3. **Tenants (`*.jobrhythm.net`):**
   - Cliente → Nginx (443) → Archivos estáticos Vue.js
   - `/api/*` → Nginx → Daphne → Middleware detecta tenant → Schema específico

4. **PDF async:**
   - SPA: `POST …/pdf/jobs/` → hilo en un Daphne → estado en Redis → poll `GET /api/pdf/jobs/<id>/`
   - Puede atender el poll la otra réplica; ambos leen el mismo Redis/media

5. **WebSocket (tiempo real):**
   - El SPA pide `POST /api/auth/ws-ticket/` con el access JWT y abre `/ws/*?ticket=`
   - El ticket dura 60 s, es de un solo uso y fija el schema. Sin ticket el socket cierra (4401)
   - Groups de Channels vía **Redis** (`{schema}.calendar_updates`, etc.) para fan-out entre réplicas
   - Nginx reescribe `X-Forwarded-Host` con `$host`. El origen del handshake se valida contra `ALLOWED_HOSTS`
   - Rutas: `/ws/calendar-updates/`, `/ws/schedule/event/{id}/`, `/ws/schedule/event/{id}/chat/`, `/ws/schedule/unread/user/{id}/`

### 1.4 Salud de contenedores y Better Stack Uptime

Objetivo con poca RAM: **recuperar** caídas de proceso (Docker) y **avisar** caídas visibles desde Internet (Better Stack), sin agentes ni Prometheus en el VPS.

#### 1.4.1 Autorreparación nativa (Docker)

| Pieza | Qué hace |
|-------|----------|
| `restart: unless-stopped` | Si el contenedor **sale** (crash), Docker lo vuelve a levantar |
| `healthcheck` | Marca `healthy` / `unhealthy` en `docker compose ps` (probe liviano, intervalo ~30 s) |

**Probes (no generan PDF ni lógica de negocio):**

| Servicio | Probe | Notas |
|----------|-------|--------|
| Postgres / Redis | `pg_isready` / `redis-cli ping` | Ya existían; `depends_on` del backend |
| Backend | `GET /api/health/` (Host `api.jobrhythm.net`) | `SELECT 1`; 200=`ok`, 503=DB down. Código: `app/project/health.py` |
| Nginx | `GET http://127.0.0.1/healthz` | Server `default_server` en puerto 80; sin TLS ni redirect |

```bash
# Estado de salud
cd /opt/chalanpro && docker compose ps

# Probar endpoint público (uptime / curl)
curl -sS https://api.jobrhythm.net/api/health/
# {"status":"ok"}

# Logs si algo falló (el “porqué” sigue en consola)
docker compose logs --tail=200 backend nginx
```

**Límites:** Compose **no** reinicia solo por estado `unhealthy` (sí por crash + `restart`). Un Daphne “colgado” pero vivo puede quedar unhealthy hasta reinicio manual (`docker compose restart backend`) o un sidecar tipo autoheal (no desplegado aún; ver backlog). Better Stack no sustituye estos logs.

#### 1.4.2 Better Stack Uptime (solo web) — cómo usarlo

Servicio externo: pega a una URL HTTPS desde fuera. **Cero RAM** en el VPS. No explica PDF/N+1/RAM; solo “¿responde el sitio?”. El detalle → `docker compose logs`.

**Cuenta y alerta (email al móvil):**

1. Crear cuenta en [https://betterstack.com](https://betterstack.com) (plan Free de Uptime basta: monitors + email).
2. Usar / verificar el email **`getjobrhythm@gmail.com`** (Gmail en el teléfono).
3. En el monitor o en la política de escalado, activar notificación por **E-mail** hacia esa cuenta.
4. En Gmail: filtrar/whitelist remitentes `@betterstack.com` para que no vaya a spam; activar notificaciones de la app Gmail en el móvil.

**Monitores recomendados (HTTP status 2xx):**

| Monitor | URL | Intervalo sugerido | Qué cubre |
|---------|-----|--------------------|-----------|
| API health | `https://api.jobrhythm.net/api/health/` | 1–3 min | Daphne + Postgres (vía `SELECT 1`) |
| SPA / login | `https://jobrhythm.net/` o `/login/` | 3–5 min | Nginx + estáticos frontend |
| Landing (opcional) | `https://www.getjobrhythm.com/` | 5–10 min | Marketing |

No hace falta monitorear `/healthz` desde Internet (solo Docker interno).

**Al crear cada monitor en Better Stack:**

1. **URL** = una de la tabla.
2. Esperar status **2xx** (o “status code” 200).
3. **How should we notify** → **E-mail** (y opcional Slack más adelante).
4. Guardar → **Send test alert** para confirmar que llega a `getjobrhythm@gmail.com`.
5. Cuando haya incidente: el email enlaza al panel; en el VPS revisar logs como arriba.

**Qué no hace Uptime:** causa raíz (PDF sync, N+1, OOM, Redis). Para telemetría interna ver `README_ESCALABILIDAD_MEJORAS.md` (O-01).

---

## 2. Estructura General del Proyecto

### 2.1 Diagrama de Estructura de Archivos

```
/opt/chalanpro/
│
├── .git/                                  # Repositorio Git (movido a la raíz - Diciembre 2024)
│
├── app/                                    # Código de la aplicación (subdirectorio)
│   ├── manage.py                          # Script de gestión de Django
│   ├── requirements.txt                   # Dependencias Python del backend
│   ├── Dockerfile.backend                 # Imagen Docker para backend Django
│   │
│   ├── project/                           # Configuración principal de Django
│   │   ├── settings.py                    # Configuración Django (ALLOWED_HOSTS, CSRF, etc.)
│   │   ├── health.py                      # GET /api/health/ (probe liviano Docker/Uptime)
│   │   ├── urls.py                        # URLs principales (tenant-specific)
│   │   ├── urls_public.py                 # URLs para schema público (onboarding, admin global)
│   │   ├── wsgi.py                        # WSGI application (legacy, no usado)
│   │   ├── asgi.py                        # ASGI application para Daphne (WebSocket)
│   │   │
│   │   ├── api/                           # Utilidades y configuración API REST
│   │   │   └── exception_handler.py       # Manejador global de excepciones DRF (409 in_use, 400 unique)
│   │   │
│   │   └── middleware/                    # Middlewares personalizados
│   │       ├── tenant_hostname.py         # Normaliza hostname (remueve puerto)
│   │       ├── dynamic_allowed_hosts.py   # Actualiza ALLOWED_HOSTS dinámicamente
│   │       ├── dynamic_csrf.py            # Actualiza CSRF_TRUSTED_ORIGINS dinámicamente
│   │       └── tenant_asgi.py             # Middleware ASGI para identificar tenant en WebSocket
│   │
│   ├── tenants/                           # App de gestión multi-tenant
│   │   ├── models.py                      # Modelos Tenant y Domain
│   │   ├── views.py                       # Vista create_tenant_onboarding()
│   │   ├── urls.py                        # Rutas de onboarding
│   │   ├── apps.py                        # TenantsConfig.ready() - carga dominios al inicio
│   │   └── management/                    # Comandos de gestión
│   │       └── commands/
│   │           ├── create_tenant.py       # Crear tenant manualmente
│   │           └── list_tenants.py        # Listar tenants
│   │
│   ├── appbilling/                        # Billing Stripe (SHARED_APPS / schema public)
│   │   ├── models.py                      # Plan, Subscription, PaymentEvent
│   │   ├── views.py                       # API billing + webhook Stripe
│   │   ├── middleware.py                  # Enforcement 402 post-trial
│   │   ├── services/                      # Stripe, access, sync, crews limits
│   │   └── management/commands/           # seed_plans, backfill_trial_dates, send_trial_reminders
│   │
│   ├── appauth/                           # Autenticación JWT tenant-bound (TENANT_APPS)
│   │   ├── authentication.py              # TenantJWTAuthentication (claim schema_name)
│   │   ├── jwt_tokens.py                  # Emisión Refresh/Access con schema_name
│   │   ├── cookies.py                     # Cookie HttpOnly de refresh (jr_refresh)
│   │   ├── urls.py                        # /api/auth/* (login, refresh, logout, me, …)
│   │   ├── views/                         # Login, session, password reset
│   │   ├── services/                      # tenant branding, tokens, password_reset
│   │   └── migrations/                    # Cleanup authtoken + tablas propias
│   │
│   ├── vuefrontend/                       # Frontend Vue.js
│   │   ├── src/
│   │   │   ├── router/                    # Vue Router (rutas públicas/privadas)
│   │   │   ├── auth/                      # authService, tokenHelpers (Bearer en memoria)
│   │   │   ├── components/                # Componentes Vue
│   │   │   │   ├── auth/                  # Login, PasswordReset, AuthShell (JR)
│   │   │   │   └── layout/
│   │   │   │       ├── NavbarComponent.vue
│   │   │   │       └── NavbarMessagesDropdown.vue
│   │   │   ├── views/                     # Vistas (OnboardingView, HomeView, etc.)
│   │   │   ├── stores/                    # Pinia stores (auth JWT, chat)
│   │   │   └── utils/
│   │   │       └── axiosConfig.js         # Interceptor Axios (Bearer, refresh, 401)
│   │   ├── dist/                          # Build de producción (generado)
│   │   └── Dockerfile.frontend            # Imagen Docker para build del frontend
│   │
│   ├── appinventory/                      # App de inventario
│   ├── appschedule/                       # App de programación
│   ├── apptransactions/                   # App de transacciones
│   ├── ctrctsapp/                         # App de contratos
│   ├── crewsapp/                          # App de equipos
│   └── auditapp/                          # App de auditoría
│
├── envs/                                  # Variables de entorno
│   ├── backend.env                        # Configuración Django (DEBUG, SECRET_KEY, ALLOWED_HOSTS, etc.)
│   ├── postgres.env                       # Credenciales PostgreSQL
│   └── pgadmin.env                        # Credenciales pgAdmin
│
├── nginx/                                 # Configuración Nginx
│   └── default.conf                       # Configuración de servidores virtuales (HTTP/HTTPS)
│
├── postgres_data/                         # Datos persistentes de PostgreSQL (volumen Docker)
│
├── certbot/                               # Certificados SSL (Let's Encrypt)
│
├── docker-compose.yml                     # Orquestación de contenedores Docker (producción)
│
├── .gitignore                             # Reglas de Git (excluye .env, postgres_data, etc.)
│
├── setup.sh                               # Script de inicialización del sistema
├── init-certbot.sh                        # Script para certificados SSL (dominio principal)
├── init-certbot-api.sh                    # Script para certificados SSL (api.chalanpro.net)
├── init-certbot-wildcard.sh               # Script para certificado SSL wildcard (*.chalanpro.net)
└── enable-https.sh                        # Script para habilitar HTTPS en Nginx
```

**Nota importante sobre la estructura del repositorio:**

- El repositorio Git (`.git/`) está ubicado en la raíz `/opt/chalanpro/` (desde Diciembre 2024)
- Esto permite incluir toda la configuración de infraestructura (Docker, Nginx, scripts) en el repositorio
- El código de la aplicación está en el subdirectorio `app/`
- Cualquier desarrollador que clone el repo tendrá todo lo necesario para levantar el stack completo

### 2.2 Descripción de Archivos Clave

#### Backend (Django)

- **`project/settings.py`**: Configuración central de Django. Define `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `TENANT_BASE_DOMAIN`, middlewares, y configuración de base de datos multi-tenant.

- **`project/middleware/tenant_hostname.py`**: Normaliza el hostname removiendo el puerto antes de que django-tenants lo procese. Ejemplo: `tenant.chalanpro.net:8000` → `tenant.chalanpro.net`.

- **`project/middleware/dynamic_allowed_hosts.py`**: Actualiza `ALLOWED_HOSTS` dinámicamente cada 5 minutos consultando los dominios activos de tenants en la BD. Permite que nuevos tenants sean reconocidos sin reiniciar el servidor.

- **`project/middleware/dynamic_csrf.py`**: Actualiza `CSRF_TRUSTED_ORIGINS` dinámicamente cada 5 minutos. Agrega orígenes HTTPS para todos los dominios de tenants activos.

- **`tenants/models.py`**: Define los modelos `Tenant` (schema_name, is_active, etc.) y `Domain` (domain, tenant FK). Base del sistema multi-tenant.

- **`tenants/views.py`**: Contiene `create_tenant_onboarding()` que procesa el formulario de onboarding, crea el tenant, schema, dominio, y ejecuta migraciones.

- **`tenants/apps.py`**: `TenantsConfig.ready()` se ejecuta al iniciar Django y carga todos los dominios activos en `CSRF_TRUSTED_ORIGINS` (carga inicial).

- **`project/api/exception_handler.py`**: Manejador global personalizado de excepciones para DRF (`REST_FRAMEWORK['EXCEPTION_HANDLER']`). Intercepta `ProtectedError` e `IntegrityError` retornando HTTP 409 (`in_use`), errores de unicidad como HTTP 400 mapeados por campo, desincronizaciones de secuencia como HTTP 500, y errores de auth tipados (`code` + `detail`) desde `appauth` (ver [2.3](#23-backend---exception-handler-y-protección-de-datos-relacionales) y [2.4](#24-autenticación-jwt-appauth)).

#### Frontend (Vue.js)

- **`vuefrontend/src/router/index.js`**: Vue Router + `beforeEach` de auth. Rutas públicas (`login`, `onboarding`, reset password, `about`, `not-found`) no exigen JWT. El resto exige access JWT usable (`authService.ensureAccess()`); si no hay access → `/login?redirect=<path>` (no basta un `jr_session` huérfano). Alias `/home` → `/`. Catch-all `/:pathMatch(.*)*` → `NotFoundView` (404 sin shell). Tras validar JWT, el guard comprueba permisos UX y billing/tenant access.

- **`vuefrontend/src/views/NotFoundView.vue`**: Página 404 pública (sin navbar/footer). Texto “Route is not found.” y CTA a login o home según haya sesión.

- **`vuefrontend/src/stores/auth.js`** + **`vuefrontend/src/auth/`**: Sesión JWT. Access en memoria; refresh en cookie HttpOnly (`jr_refresh`, path `/api/auth/`) o body según `AUTH_USE_REFRESH_COOKIE`; flag no secreto `jr_session` en `localStorage` para multi-tab; `userPermissions` en `localStorage` solo para UX (Django Permissions siguen siendo autoridad en backend).

- **`vuefrontend/src/utils/axiosConfig.js`**: Interceptor de Axios que:
  - Envía `Authorization: Bearer <access>`
  - Ante 401, intenta refresh silencioso y reintenta la petición
  - Si el refresh falla, limpia sesión y redirige a `/login` (excepto rutas públicas)
  - `withCredentials` para enviar/recibir la cookie de refresh

- **`vuefrontend/src/components/auth/`**: Login / forgot / reset / account-suspended al design system JR (`AuthShell`, branding vía `/api/auth/tenant-context/`). `LoginView` respeta `?redirect=` tras login exitoso (solo paths relativos seguros).

- **`vuefrontend/src/components/layout/NavbarComponent.vue`**: Shell principal. Se oculta con `meta.hideNavbar`. Sin sesión JWT no muestra ítems de menú (p. ej. Communities Map sin `permission` ya no aparece a invitados).

- **`vuefrontend/src/components/layout/NavbarMessagesDropdown.vue`**: Componente de mensajes. Verifica si debe mostrarse antes de hacer llamadas API para evitar 401 en rutas públicas.

- **Design System / frontend upgrade (`vuefrontend/src/ui/README.md`)**: libro de reglas JR para pantallas migradas a `JRPage` / `.jr-pilot` (piloto: Product Form y Product List). Incluye tokens, primitivos, normas de formularios (hint debajo del campo, no tooltip como canal único; PrimeVue `Message` para consecuencias; grid 3 columnas en desktop) y isolation. Detalle de listas: `vuefrontend/src/ui/LIST_VIEWS.md`. `FORMS.md` es alias de la sección de formularios del README. CSS: `vuefrontend/src/assets/css/jr-design-system.css`. No sustituyen Navbar/Footer ni el skin Bootstrap global. Overlays portaleados (p. ej. menús) usan `.jr-overlay`, no el `jr-pilot` de página. `app/docs/ai-guidelines.md` es obsoleto como guía visual del upgrade.

- **`JRRowActions`**: acciones de fila reutilizables. En desktop, botones PrimeVue `text` con **icono + label** (View/Edit/Delete o equivalentes; Duplicate usa `CopyIcon`). Nunca icon-only en desktop. En móvil, kebab + `Menu` popup con los mismos ítems, iconos y color por severity. Es presentacional: el padre decide qué acciones pasar (permisos, confirmación de delete, navegación). Primer consumidor: `vuefrontend/src/views/inventory/ProductListView.vue`.

#### Infraestructura

- **`docker-compose.yml`**: Define los 5 servicios (postgres, backend, frontend, nginx, pgadmin), volúmenes, redes, y dependencias.

- **`nginx/default.conf`**: Configuración de Nginx con:
  - Redirección HTTP → HTTPS
  - Servidor para `chalanpro.net` (frontend)
  - Servidor para `api.chalanpro.net` (API/Admin)
  - Servidor wildcard `*.chalanpro.net` (tenants)
  - Headers de seguridad (HSTS, X-Frame-Options, etc.)
  - **Resolución DNS dinámica**: Configurado con `resolver 127.0.0.11 valid=10s` y variables `$backend_upstream` para evitar errores 502 cuando el backend cambia de IP. Esto fuerza a Nginx a re-resolver el nombre del servicio `backend` en cada petición, evitando problemas de caché DNS cuando los contenedores se reinician.

- **`envs/backend.env`**: Variables de entorno del backend:
  - `DEBUG=False`
  - `ALLOWED_HOSTS` (incluye wildcard `*.jobrhythm.net` / legacy según despliegue)
  - `CSRF_TRUSTED_ORIGINS` (incluye wildcard HTTPS)
  - `TENANT_BASE_DOMAIN=jobrhythm.net`
  - JWT: `AUTH_USE_REFRESH_COOKIE`, `AUTH_REFRESH_COOKIE_SECURE`, `AUTH_ACCESS_TOKEN_MINUTES`, `AUTH_REFRESH_TOKEN_DAYS` (ver [2.4](#24-autenticación-jwt-appauth))

### 2.3 Backend - Exception Handler y Protección de Datos Relacionales

El sistema incluye un manejador personalizado de excepciones (`project/api/exception_handler.py`) configurado en `REST_FRAMEWORK['EXCEPTION_HANDLER']` que garantiza una respuesta uniforme y segura ante intentos de eliminación de entidades con datos relacionados:

- **ProtectedError**: Captura intentos de eliminar registros que están en uso por otros modelos (`on_delete=models.PROTECT`), devolviendo HTTP 409 Conflict con ejemplos de registros bloqueantes.
- **IntegrityError**: Maneja violaciones de restricciones de base de datos (foreign keys, constraints) con el mismo patrón (409 para FK/in-use; 400 para constraints UNIQUE con mapeo amigable por campo).
- **Respuesta consistente**: Siempre devuelve la estructura:
  ```json
  {
    "detail": "This record is in use and cannot be deleted. Inactivate it instead.",
    "code": "in_use",
    "examples": ["..."]
  }
  ```
- **Frontend**: El cliente HTTP global (`utils/axiosConfig.js`) intercepta automáticamente las respuestas `409` con `code: "in_use"` en peticiones `DELETE` y muestra una alerta visual con SweetAlert (`"This record is in use and cannot be deleted. Inactivate it instead."`).

#### Regla de Protección para Cuentas de Trabajo (`WorkAccount`)

Una cuenta de obra (`WorkAccount`) no puede ser eliminada si tiene alguno de los siguientes datos relacionados:

- **Chat**: Mensajes globales de chat vinculados a la obra (`EventChatMessage.work_account`, `on_delete=models.PROTECT`).
- **Notes**: Notas de obra (`EventNote.work_account`) si contienen texto o apuntes registrados.
- **Folder**: Imágenes o planos subidos en el folder de la obra (`EventImage.work_account`, `on_delete=models.PROTECT`).
- **Contracts**: Contratos asociados (`Contract.work_account`, `on_delete=models.PROTECT`).
- **Transactions**: Transacciones y documentos contables u operacionales (`Document.work_account`, `on_delete=models.PROTECT`).
- **Schedule (Eventos y Borradores)**: Citas programadas en el calendario (`Event.work_account`, `on_delete=models.PROTECT`) o borradores pendientes (`EventDraft.work_account`, `on_delete=models.PROTECT`).

La validación se ejecuta tanto en cascada relacional de PostgreSQL (`PROTECT`) como en validación de aplicación previa (`WorkAccount.raise_if_deletion_blocked()`) invocada en `WorkAccountViewSet.perform_destroy()`.

#### Regla de Protección para Eventos del Calendario (`Event`)

Un evento del calendario (`Event`) no puede ser eliminado (ni mediante borrado físico ni mediante soft-delete `?deleted=true` desde `/api/schedule/{id}/`) si tiene alguno de los siguientes datos relacionados:

- **Chat**: Mensajes de chat asociados al evento (`EventChatMessage.event`, `on_delete=models.PROTECT`).
- **Notes**: Notas del evento (`EventNote.event`) cuando contienen anotaciones.
- **Folder**: Imágenes o fotografías asociadas al evento (`EventImage.event`, `on_delete=models.PROTECT`).
- **Contracts**: Contratos vinculados al evento (`Contract.schedule`, `on_delete=models.PROTECT`, `related_name='contracts'`).

La validación se efectúa mediante `Event.raise_if_deletion_blocked()` en `EventViewSet.destroy()` y mediante restricciones de integridad en clave foránea (`PROTECT`), retornando HTTP 409 con el detalle de las dependencias encontradas.

### 2.4 Autenticación JWT (`appauth`)

JobRhythm usa **Simple JWT tenant-bound**. Se retiró `rest_framework.authtoken` (Token DRF permanente en `localStorage`). Los usuarios, grupos y permisos de Django (`auth.User`, `Group`, `Permission`) **no cambian**: el JWT solo identifica al usuario; la autoridad de permisos sigue en el backend.

#### Modelo

| Pieza               | Dónde                                                                                                 | Rol                                                                                                  |
| ------------------- | ----------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| Access JWT          | Memoria del navegador (`Authorization: Bearer …`)                                                     | 30 min (`AUTH_ACCESS_TOKEN_MINUTES=30`). El SPA lo renueva con el refresh unos 2 min antes de vencer |
| Refresh JWT         | Cookie HttpOnly `jr_refresh` (path `/api/auth/`, host-only) o body si `AUTH_USE_REFRESH_COOKIE=False` | ~7 días (`AUTH_REFRESH_TOKEN_DAYS`); rotación + blacklist                                            |
| Claim `schema_name` | Dentro del access y del refresh                                                                       | Debe coincidir con el schema del request; si no → rechazo                                            |
| `userPermissions`   | `localStorage`                                                                                        | Solo UX (menú/rutas); no es secreto ni autoridad                                                     |
| `jr_session`        | `localStorage` (`'1'`)                                                                                | Flag no secreto para que otras pestañas sepan llamar a `/api/auth/refresh/`                          |

`DEFAULT_AUTHENTICATION_CLASSES` = `appauth.authentication.TenantJWTAuthentication`. Apps tenant: `appauth` + `rest_framework_simplejwt.token_blacklist`.

#### Endpoints (`/api/auth/*`, URLconf de tenant)

| Método | Ruta                         | Auth                              | Descripción                                                                                |
| ------ | ---------------------------- | --------------------------------- | ------------------------------------------------------------------------------------------ |
| POST   | `/api/auth/login/`           | Público (throttle IP/usuario)     | Credenciales → access (+ cookie/body refresh) + permisos + branding                        |
| POST   | `/api/auth/refresh/`         | Cookie `jr_refresh`, mismo origen | Nuevo access. En modo cookie no lee body ni `X-Refresh-Token`. Un fallo no borra la cookie |
| POST   | `/api/auth/logout/`          | Cookie o Bearer, mismo origen     | Blacklist de los refresh + borra cookie                                                    |
| POST   | `/api/auth/ws-ticket/`       | Bearer                            | Ticket de 60 s y un solo uso para el handshake WebSocket                                   |
| GET    | `/api/auth/me/`              | Bearer                            | Usuario + permisos + branding tenant                                                       |
| GET    | `/api/auth/permissions/`     | Bearer                            | Lista `user.get_all_permissions()`                                                         |
| GET    | `/api/auth/validate/`        | Bearer                            | `{ "valid": true\|false }` (guard del router)                                              |
| GET    | `/api/auth/tenant-context/`  | Público                           | Nombre y logo del workspace. No devuelve `schema_name`                                     |
| POST   | `/api/auth/password/forgot/` | Público (throttle)                | Email de reset                                                                             |
| POST   | `/api/auth/password/reset/`  | Público                           | Nueva contraseña; invalida refresh outstanding del usuario                                 |

Prefijo `/api/auth/` está **exento** del enforcement de trial/billing (`TenantAccessEnforcementMiddleware`) para permitir login y refresh.

#### Flujo SPA

1. Login → access en memoria + cookie refresh + `jr_session` + permisos UX.
2. Cada API → `Bearer` access.
3. Unos 2 min antes de que venza el access (30 min), el SPA llama `/api/auth/refresh/` y guarda el access nuevo. `navigator.locks` deja una sola renovación a la vez entre pestañas. Si una petición recibe 401, axios hace el mismo refresh y reintenta; si el refresh falla → logout y `/login`.
4. Nueva pestaña: lee `jr_session`, llama refresh, rehidrata access.
5. Logout / reset password → blacklist de los refresh del usuario. El access ya emitido sigue válido hasta que vence (hasta 30 min).

#### Guard del router (`vuefrontend/src/router/index.js`)

| Caso                                                              | Comportamiento                          |
| ----------------------------------------------------------------- | --------------------------------------- |
| Ruta pública (`login`, `onboarding`, reset, `about`, `not-found`) | Entra sin JWT                           |
| Ruta protegida sin access JWT                                     | Redirect a `/login?redirect=<ruta>`     |
| Path desconocido                                                  | `NotFoundView` (404; sin navbar/footer) |
| Alias `/home`                                                     | Redirect a `/` (home autenticado)       |
| JWT ok + sin permiso UX                                           | Alerta y se cancela la navegación       |
| JWT ok + tenant/billing bloqueado                                 | `/account-suspended` o `/billing`       |

El login, tras éxito, navega a `redirect` si es un path relativo seguro (`/…`); si no, a `/`.

El menú del shell (`NavbarComponent`) **no lista módulos** si no hay sesión (`canAccessMenuItem` exige login), aunque el ítem no declare `permission`.

#### Variables de entorno (VPS: `envs/backend.env`)

| Variable                       | Default                 | Notas                                                                                                                |
| ------------------------------ | ----------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `AUTH_ACCESS_TOKEN_MINUTES`    | `30`                    | Vida del access (30 minutos)                                                                                         |
| `AUTH_REFRESH_TOKEN_DAYS`      | `7`                     | Vida del refresh / cookie `Max-Age`                                                                                  |
| `AUTH_USE_REFRESH_COOKIE`      | `True`                  | Preferido multi-tab (mismo origen vía Nginx)                                                                         |
| `AUTH_REFRESH_COOKIE_SECURE`   | `True` si `DEBUG=False` | En prod HTTPS debe ser `True`                                                                                        |
| `AUTH_REFRESH_COOKIE_NAME`     | `jr_refresh`            |                                                                                                                      |
| `AUTH_REFRESH_COOKIE_PATH`     | `/api/auth/`            |                                                                                                                      |
| `AUTH_REFRESH_COOKIE_SAMESITE` | `Lax`                   |                                                                                                                      |
| `DJANGO_SECRET_KEY`            | obligatoria             | Sin esta variable el proceso no arranca. No hay clave de respaldo en el código                                       |
| `CORS_ALLOW_ALL_ORIGINS`       | `False`                 | Orígenes explícitos (`jobrhythm.net`, landing y, en `DEBUG`, la red local). No combinarlo con credenciales en `True` |

#### Cierres de seguridad (sept. 2026)

Aplican en el VPS al desplegar esta revisión (`deploy-vps.sh`). No cambian solos el servidor que ya está corriendo.

- WebSocket: ticket de un uso y grupos con `schema_name`. Notas de work order: HTML limitado a las etiquetas de Quill.
- Refresh/logout en modo cookie: solo `jr_refresh`, mismo origen, throttle 30/min. La IP de login sale de `X-Real-IP`.
- El enlace de restablecimiento usa el host ya validado por Django. Nginx fija `X-Forwarded-Host $host`.
- Sin sesión: 401 en contratos, constructores, comunidades, documentos y cuadrillas. La lista de contratos exige `view_contract`; transacciones, `view_document`. Leer cuadrillas sigue abierto con solo la sesión; crear o cambiar exige el permiso de modelo.
- pgAdmin en `docker-compose.yml` publica `127.0.0.1:5050:80`.

#### Migraciones al desplegar

Tras pull de esta migración auth:

```bash
docker compose exec -T backend python manage.py migrate_schemas
```

Incluye `tenants.0007_drop_authtoken_tables` (public) y `appauth.0001_drop_authtoken_tables` (cada tenant): elimina `authtoken_token` y filas huérfanas de `django_migrations` para `authtoken`. Las tablas de blacklist JWT viven en cada schema de tenant.

#### Qué ya no existe

- `rest_framework.authtoken` / `TokenAuthentication` / señal `create_auth_token`
- Rutas legacy `/api/login/`, `/api/logout/`, `/api/validate-token/`, etc. (sin aliases)
- `localStorage.authToken` (se limpia al iniciar sesión nueva; clave legacy solo para borrado)

---

## 2.1 Flujo del Proceso de Creación de Tenant

### 2.1.1 Diagrama de Flujo

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. USUARIO ACCEDE A ONBOARDING                                  │
│    URL: https://www.jobrithm.net/onboarding                     │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ 2. FRONTEND (Vue.js)                                            │
│    - Router detecta ruta pública (/onboarding)                  │
│    - Navbar se oculta (meta.hideNavbar: true)                   │
│    - Usuario completa formulario (nombre, email, etc.)          │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ 3. PETICIÓN HTTP POST (paso 1 — solicitud)                      │
│    POST /api/onboarding/                                        │
│    Body: FormData + turnstile_token + datos del wizard          │
│    Host: api.jobrhythm.net (schema public)                      │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ 3b. PROTECCIONES DE SEGURIDAD (ver sección 6.5)                 │
│    - Nginx limit_req (1 req/min por IP en /api/onboarding/)     │
│    - DRF throttling (IP + email)                                 │
│    - Cloudflare Turnstile (CAPTCHA server-side)                 │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ 4. NGINX → BACKEND (schema public)                               │
│    - Throttling / CAPTCHA / validación de formulario            │
│    - Guarda OnboardingPendingRegistration (sin crear schema)    │
│    - Envía email: {FRONT_URL}/onboarding/verify?token=...       │
│    - Respuesta 202: verification_required: true                 │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ 5. USUARIO CONFIRMA EMAIL                                       │
│    GET /onboarding/verify?token=...  →  POST /api/onboarding/verify/ │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ 6. VISTA: verify_onboarding_email() → provision_tenant_workspace│
│    (tenants/services/onboarding_provision.py)                   │
│    - Valida token, expiración y email no registrado             │
│    - Genera schema_name y dominio únicos                        │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ 7. CREACIÓN DEL TENANT (solo tras verificación)               │
│    - Tenant.objects.create(                                     │
│        name="Chalan Onboarding",                                │
│        schema_name="chalan-onboarding",                         │
│        ...                                                      │
│      )                                                          │
│    - django-tenants crea automáticamente el schema en PostgreSQL│
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ 8. CREACIÓN DEL DOMINIO                                         │
│    - Domain.objects.create(                                     │
│        domain="chalan-onboarding.chalanpro.net",                │
│        tenant=tenant,                                           │
│        is_primary=True                                          │
│      )                                                          │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ 9. EJECUCIÓN DE MIGRACIONES                                     │
│    - migrate_schemas --schema chalan-onboarding                 │
│    - Crea todas las tablas en el nuevo schema                   │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ 10. ACTUALIZACIÓN DINÁMICA                                      │
│     - El dominio se agrega a la BD (schema 'public')            │
│     - En la próxima petición (máx 5 min), los middlewares:     │
│       * DynamicAllowedHostsMiddleware detecta el nuevo dominio  │
│       * DynamicCSRFMiddleware agrega https://... a CSRF         │
│     - NO se requiere reiniciar el servidor                      │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ 11. RESPUESTA AL FRONTEND                                       │
│     {                                                            │
│       "success": true,                                          │
│       "tenant": {...},                                          │
│       "domain": "chalan-onboarding.chalanpro.net",              │
│       "redirect_url": "https://chalan-onboarding.chalanpro.net/login/"│
│     }                                                            │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ 12. REDIRECCIÓN DEL USUARIO                                     │
│     window.location.href = "https://chalan-onboarding.chalanpro.net/login/"│
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ 13. PRIMERA PETICIÓN AL DOMINIO DEL TENANT                      │
│     GET https://chalan-onboarding.chalanpro.net/login/          │
│     - Nginx recibe en wildcard *.chalanpro.net                  │
│     - Proxy a backend:8000                                      │
│     - Middleware detecta tenant por hostname                    │
│     - Cambia a schema 'chalan-onboarding'                       │
│     - Frontend se sirve (mismo build para todos los tenants)    │
└─────────────────────────────────────────────────────────────────┘
```

### 2.1.2 Puntos Clave del Flujo

1. **Onboarding en Schema Público**: El formulario se procesa en el schema `public` (dominio `api.jobrhythm.net`). La creación del schema del tenant ocurre **solo** tras verificar el email ([6.5](#65-remediación-de-seguridad--onboarding-público)).
2. **Protección anti-abuso**: Throttling DRF, `limit_req` en Nginx, Turnstile y verificación de email en `POST /api/onboarding/` antes de provisionar.

3. **Creación Automática del Schema**: `django-tenants` crea automáticamente el schema en PostgreSQL cuando se crea un `Tenant` con `auto_create_schema=True` (tras la verificación de email).

4. **Actualización Dinámica**: Los middlewares `DynamicAllowedHostsMiddleware` y `DynamicCSRFMiddleware` actualizan las configuraciones cada 5 minutos, permitiendo que nuevos tenants funcionen sin reiniciar.

5. **Mismo Frontend para Todos**: Todos los tenants comparten el mismo build del frontend Vue.js. El backend detecta el tenant por hostname y cambia al schema correspondiente.

---

## 2.2 Configuraciones para Dominio, Tenant y DNS

### 2.2.1 Configuración de DNS en Hostinger

**IP del VPS:** obtener en **hPanel → VPS** (usar `<IP-VPS>` en los registros A; no fijar la IP en Git si el servidor cambia).

**Panel DNS:** https://hpanel.hostinger.com/domain/jobrithm.net/dns

| Tipo      | Name | Points to / Content | TTL   | Propósito                                   |
| --------- | ---- | ------------------- | ----- | ------------------------------------------- |
| **A**     | @    | <IP-VPS>            | 14400 | Frontend principal                          |
| **A**     | api  | <IP-VPS>            | 14400 | API REST y Admin Django                     |
| **A**     | \*   | <IP-VPS>            | 14400 | Subdominios dinámicos de tenants (wildcard) |
| **CNAME** | www  | jobrithm.net        | 300   | Frontend (www)                              |
| **CAA**   | @    | (varios)            | 14400 | Certificados SSL                            |

**Nota:** El registro wildcard `*` permite que cualquier subdominio (ej: `tenant1.`jobrhythm.net`(legacy`jobrithm.net`)) resuelva a la IP del servidor.

### 2.2.2 Configuración de Certificados SSL

**Certificado Wildcard actual:** `*.`jobrhythm.net`(legacy`jobrithm.net`)

Este certificado cubre:

- ``jobrhythm.net` (legacy `jobrithm.net`)
- `www.`jobrhythm.net`(legacy`jobrithm.net`)
- `api.`jobrhythm.net`(legacy`jobrithm.net`)
- `*.`jobrhythm.net`(legacy`jobrithm.net`) (cualquier subdominio de tenant)

**Ubicación:** `/etc/letsencrypt/live/jobrithm.net/`

**Compatibilidad temporal:** se mantiene certificado/dominios de `chalanpro.net` durante transición y rollback controlado.

#### 2.2.2.1 Renovación wildcard automática (API DNS Hostinger)

Hostinger expone una **API** para gestionar DNS (documentación: [developers.hostinger.com](https://developers.hostinger.com)). Con un token de API se puede automatizar el desafío DNS y renovar el wildcard sin tocar el panel.

**Certificados relevantes en el VPS**

| Lineage Certbot | Dominios | Uso nginx | Notas |
|-----------------|----------|-----------|-------|
| `jobrhythm.net-0001` | `jobrhythm.net`, `*.jobrhythm.net` | Tenants / API / frontend SaaS | **Producción** (wildcard) |
| `jobrhythm.net` | hosts concretos vía webroot | No es el wildcard | Renueva solo con HTTP-01 |
| `jobrithm.net` | `jobrithm.net`, `*.jobrithm.net` | Legacy | Mantener mientras haya redirects |

**Requisitos**

1. Token de API en Hostinger: hPanel → Perfil → [API](https://hpanel.hostinger.com/profile/api). Guardarlo en:
   - `/root/.hostinger-api-token` (solo el valor; `chmod 600`) — usado por cron/scripts.
   - `/root/.hostinger-api.env` (`HOSTINGER_API_TOKEN=...`; `chmod 600`) — usado por `certbot.service`.
2. En el VPS (donde corre certbot), instalar el SDK y dejar el token disponible:

   ```bash
   sudo apt-get install -y python3.12-venv
   python3 -m venv /opt/chalanpro/.venv-hostinger
   /opt/chalanpro/.venv-hostinger/bin/pip install hostinger_api
   ```

   **Dependencia operativa requerida (obligatoria):**
   - El virtualenv `/opt/chalanpro/.venv-hostinger` debe existir y contener `hostinger_api`.
   - Los hooks `scripts/certbot_hostinger_auth.py` y `scripts/certbot_hostinger_cleanup.py` dependen de ese entorno para la validación DNS-01.
   - Sin este virtualenv (o sin `HOSTINGER_API_TOKEN` en el entorno de certbot), la renovación del wildcard de `jobrhythm.net` (y legacy `jobrithm.net`) fallará.

3. Scripts en el repo (en el VPS, típicamente en `scripts/`):
   - `certbot_hostinger_auth.py` — manual-auth-hook: añade el TXT `_acme-challenge` vía API.
   - `certbot_hostinger_cleanup.py` — manual-cleanup-hook: borra ese TXT tras la validación.
   - `renew_wildcard_certbot_auto.sh` — script histórico para `chalanpro.net`.
   - `renew_wildcard_certbot_auto_domain.sh` — script parametrizable por dominio/email (recomendado).

**Cómo se renueva solo (vía principal)**

Ubuntu corre `certbot.timer` (~2×/día), que ejecuta `certbot renew`. Los wildcards usan DNS-01 con los hooks de Hostinger, así que el servicio **debe** recibir el token:

```ini
# /etc/systemd/system/certbot.service.d/hostinger-dns.conf
[Service]
EnvironmentFile=/root/.hostinger-api.env
```

Tras editar: `sudo systemctl daemon-reload`.

Tras un renew exitoso, el hook de deploy recarga nginx:

```bash
# /etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh
# → docker compose exec nginx nginx -s reload (fallback: restart)
```

Certbot solo renueva cuando faltan ≤30 días (`renew_before_expiry`). Comprobar:

```bash
systemctl list-timers certbot.timer
journalctl -u certbot.service -n 50 --no-pager
sudo -E bash -c 'set -a; source /root/.hostinger-api.env; set +a; certbot renew --dry-run --cert-name jobrhythm.net-0001'
```

**Uso (renovación manual forzada con API)**

```bash
HOSTINGER_API_TOKEN=$(cat /root/.hostinger-api-token) \
  /opt/chalanpro/scripts/renew_wildcard_certbot_auto_domain.sh \
  --domain jobrhythm.net --email admin@jobrhythm.net
```

**Cron de respaldo (día 1 de cada mes, 03:00)**

Complementa al timer (por si systemd falla). Incluir **producción** y, si aún aplica, legacy:

```bash
0 3 1 * * HOSTINGER_API_TOKEN=$(cat /root/.hostinger-api-token) /opt/chalanpro/scripts/renew_wildcard_certbot_auto_domain.sh --domain jobrhythm.net --email admin@jobrhythm.net
0 3 1 * * HOSTINGER_API_TOKEN=$(cat /root/.hostinger-api-token) /opt/chalanpro/scripts/renew_wildcard_certbot_auto_domain.sh --domain jobrithm.net --email admin@jobrithm.net
```

> Nota histórica (nov 2026): el cron solo tenía `jobrithm.net` y `certbot.timer` renovaba wildcards **sin** token → `jobrhythm.net-0001` venció (`NET::ERR_CERT_DATE_INVALID`). Se corrigió renovando el cert, cableando `EnvironmentFile` al servicio y añadiendo el cron de `jobrhythm.net`.

### 2.2.3 Configuración de Tenant en Django

**Variables de Entorno (`envs/backend.env`):**

```bash
TENANT_BASE_DOMAIN=jobrhythm.net
ALLOWED_HOSTS="chalanpro.net,*.chalanpro.net,...,jobrithm.net,*.jobrithm.net,...,jobrhythm.net,*.jobrhythm.net,www.jobrhythm.net,api.jobrhythm.net,...,<IP-VPS>,localhost,127.0.0.1"
CSRF_TRUSTED_ORIGINS=...,https://jobrithm.net,...,https://jobrhythm.net,...,https://*.jobrhythm.net
EMAIL_DEFAULT_FROM=noreply@jobrhythm.net
LANDING_CONTACT_TO_EMAIL=team@jobrhythm.net
```

**Configuración en `project/settings.py`:**

```python
TENANT_BASE_DOMAIN = os.environ.get('TENANT_BASE_DOMAIN', 'jobrhythm.net')
PUBLIC_SCHEMA_URLCONF = 'project.urls_public'  # URLs para schema público
```

### 2.2.4 Estructura de Dominios en Base de Datos

**Schema `public` (tabla `tenants_domain`):**

| id  | domain                            | tenant_id  | is_primary |
| --- | --------------------------------- | ---------- | ---------- |
| 1   | `chalanpro.net`                   | 1 (public) | true       |
| 2   | `api.chalanpro.net`               | 1 (public) | false      |
| 3   | `chalan-onboarding.chalanpro.net` | 2          | true       |
| 4   | `tenant2.chalanpro.net`           | 3          | true       |

**Nota:** Cada tenant tiene al menos un dominio en `tenants_domain`. El dominio primario (`is_primary=True`) es el que se usa para identificar el tenant.

---

## 3. Comandos Rápidos - PostgreSQL en Docker

### 3.1 Conexión a PostgreSQL

```bash
# Acceder a PostgreSQL desde el contenedor
docker compose exec postgres psql -U chalanpro_user -d chalanpro

# Desde el host (si PostgreSQL está expuesto)
psql -h localhost -p 5432 -U chalanpro_user -d chalanpro
```

### 3.2 Consultas Útiles

```sql
-- Listar todos los schemas (tenants)
SELECT schema_name FROM information_schema.schemata
WHERE schema_name NOT IN ('pg_catalog', 'information_schema', 'pg_toast');

-- Listar tenants activos
SELECT id, name, schema_name, is_active FROM tenants_tenant;

-- Listar dominios de tenants
SELECT d.domain, t.name, t.schema_name
FROM tenants_domain d
JOIN tenants_tenant t ON d.tenant_id = t.id;

-- Cambiar a schema de un tenant específico
SET search_path TO "chalan-onboarding";

-- Ver tablas en el schema actual
\dt

-- Volver al schema público
SET search_path TO public;
```

### 3.3 Backup y Restauración

```bash
# Backup completo de la base de datos
docker compose exec postgres pg_dump -U chalanpro_user chalanpro > backup_$(date +%Y%m%d).sql

# Backup de un schema específico (tenant)
docker compose exec postgres pg_dump -U chalanpro_user -n "chalan-onboarding" chalanpro > backup_tenant.sql

# Restaurar backup completo
docker compose exec -T postgres psql -U chalanpro_user chalanpro < backup_20241213.sql

# Backup con compresión
docker compose exec postgres pg_dump -U chalanpro_user -Fc chalanpro > backup_$(date +%Y%m%d).dump

# Restaurar backup comprimido
docker compose exec -T postgres pg_restore -U chalanpro_user -d chalanpro backup_20241213.dump
```

### 3.4 Gestión de Tenants

```bash
# Listar todos los tenants
docker compose exec backend python manage.py list_tenants

# Crear tenant manualmente
docker compose exec backend python manage.py create_tenant \
  --name "Mi Tenant" \
  --schema mi-tenant \
  --domain mi-tenant.chalanpro.net

# Crear superusuario para un tenant
docker compose exec backend python manage.py create_tenant_superuser \
  --schema mi-tenant \
  --username admin \
  --email admin@example.com \
  --password '<contraseña-segura>'
```

---

## 4. Cómo Desplegar Cambios

### 4.1 Desplegar Cambios en el Backend

```bash
# 1. Acceder al directorio raíz del proyecto (donde está .git)
cd /opt/chalanpro

# 2. Actualizar código desde Git
git fetch origin && git checkout main_deploy && git pull origin main_deploy

# 3. Reconstruir y reiniciar el contenedor backend
cd /opt/chalanpro
docker compose up -d --build backend

# 4. Ejecutar migraciones (si hay cambios en modelos)
docker compose exec backend python manage.py migrate_schemas

# 5. Recopilar archivos estáticos (si hay cambios)
docker compose exec backend python manage.py collectstatic --noinput

# 6. Verificar logs
docker compose logs -f backend

docker compose logs -f nginx backend

# 7. Log de WebSocket
docker compose logs -f backend | grep -i "websocket\|tenant"
```

**Migraciones multi-tenant (`migrate_schemas`):** Conviene ejecutar **`migrate_schemas`** en el servidor tras desplegar **cualquier cambio en modelos**, incluyendo migraciones sobre la app compartida **`tenants`** en el schema **public** (por ejemplo nuevas columnas en el modelo **Tenant**, como **`landing_selected_plan`**). Para migrar sólo **public** o un schema de empresa concreto: ver **§8.2 Gestión Django** (`migrate_schemas --schema public`, etc.), según la práctica habitual del equipo.

**URL de onboarding en producción (landing / CTAs):** `https://www.jobrithm.net/onboarding`. Parámetro opcional desde pricing: `?plan=starter`, `professional` o `enterprise` (debe coincidir con el onboarding / `planFromQuery.js`).

**Nota:** Si solo cambias código Python (sin cambios en modelos), no necesitas ejecutar migraciones. Solo reconstruye y reinicia.

**Importante sobre WebSocket:** El servidor backend usa **Daphne (ASGI)** en lugar de Gunicorn (WSGI) para soportar conexiones WebSocket. Esto permite actualizaciones en tiempo real del calendario y notificaciones. El cambio se realizó en `docker-compose.yml` y `Dockerfile.backend`.

### 4.2 Desplegar Cambios en el Frontend

```bash
# 1. Acceder al directorio raíz del proyecto (donde está .git)
cd /opt/chalanpro

# 2. Actualizar código desde Git
git fetch origin && git checkout main_deploy && git pull origin main_deploy

# 3. Reconstruir el frontend (esto compila Vue.js)
cd /opt/chalanpro
docker compose up -d --build frontend

# 4. Reiniciar Nginx para servir los nuevos archivos estáticos
docker compose restart nginx

# 5. Verificar logs
docker compose logs -f frontend
```

**Nota:** El build del frontend puede tardar 1-2 minutos. Los archivos compilados se copian a `./app/vuefrontend/dist/` que es servido por Nginx.

**Favicon (icono del sitio/ERP):** Si no se ve el favicon en el navegador, es porque no existe el archivo `favicon.ico` en la carpeta `app/vuefrontend/public/`. Para que aparezca: (1) colocar tu `favicon.ico` en `app/vuefrontend/public/`, (2) reconstruir el frontend (`docker compose up -d --build frontend`) y (3) reiniciar Nginx. El `index.html` ya referencia `<link rel="icon" href=".../favicon.ico">`; solo falta el archivo en `public/` para que el build lo copie a la raíz del sitio.

### 4.3 Desplegar Cambios en Ambos (Backend + Frontend)

```bash
# 1. Actualizar código
cd /opt/chalanpro
git fetch origin && git checkout main_deploy && git pull origin main_deploy

# 2. Reconstruir ambos servicios
cd /opt/chalanpro
docker compose up -d --build backend frontend

# 3. Ejecutar migraciones (si es necesario)
docker compose exec backend python manage.py migrate_schemas
docker compose exec backend python manage.py collectstatic --noinput

# 4. Reiniciar Nginx
docker compose restart nginx

# 5. Verificar estado
docker compose ps
docker compose logs -f
```

### 4.4 Desplegar Solo Landing (sin backend)

Para cambios exclusivamente de la landing (HTML/CSS/imagenes en `landing/`), usar el script dedicado:

```bash
sudo /opt/chalanpro/scripts/deploy-landing-vps.sh
```

**Flujo del script (`scripts/deploy-landing-vps.sh`):**

1. Actualiza código desde `origin/main_deploy` (fetch + checkout + pull `--ff-only`).
2. Reinicia solo `nginx` (no reconstruye `backend`/`frontend`, no migraciones).
3. Ejecuta smoke test HTTP(S) a la landing (`https://getjobrhythm.com` por defecto).

**Opciones útiles:**

```bash
# No hacer pull (usar código ya presente localmente)
sudo /opt/chalanpro/scripts/deploy-landing-vps.sh --no-pull

# Verificar otra URL de landing
sudo /opt/chalanpro/scripts/deploy-landing-vps.sh --url=https://www.getjobrhythm.com
```

**Cuándo usarlo:** cuando el commit trae solo cambios en `landing/src` y/o `landing/dist`.  
**Cuándo NO usarlo:** si hay cambios en backend, frontend SPA, modelos o migraciones.

---

## 4.1 Estructura de Branches de Git

**⚠️ IMPORTANTE - Cambio en la Estructura del Repositorio (Diciembre 2024):**

El repositorio Git se movió de `/opt/chalanpro/app/` a `/opt/chalanpro/` para incluir toda la configuración de infraestructura (Docker, Nginx, scripts) en el repositorio. Esto permite que cualquier desarrollador que clone el repo tenga todo lo necesario para levantar el stack completo.

**Estructura actual:**

- Repositorio Git: `/opt/chalanpro/.git/` (raíz del proyecto)
- Código de aplicación: `/opt/chalanpro/app/` (subdirectorio)
- Configuración Docker: `/opt/chalanpro/docker-compose.yml` (en el repo)
- Configuración Nginx: `/opt/chalanpro/nginx/` (en el repo)
- Scripts de utilidad: `/opt/chalanpro/*.sh` (en el repo)

**Archivos excluidos del repositorio (en `.gitignore`):**

- `envs/*.env` (archivos con secretos, solo templates `.example.env` están en el repo)
- `postgres_data/` (datos de base de datos)
- `certbot/` (certificados SSL)
- `backups/` (backups de base de datos)

### 4.1.1 Branches actuales (junio 2026)

| Rama                                               | Uso                                                              |
| -------------------------------------------------- | ---------------------------------------------------------------- |
| **`main_deploy`**                                  | Producción VPS — `deploy-vps.sh` / `deploy-landing-vps.sh`       |
| **`develop`**                                      | Staging VPS — `/opt/chalanpro-stage`, `deploy-staging.sh`        |
| **`dev_local_primevue`** / **`dev_local_status`**  | Desarrollo ubuntu-house                                          |
| **`main`**, **`dev_local_inv-img`**                | Históricas (no desplegar a prod)                                 |

```bash
cd /opt/chalanpro
git branch -a
```

### 4.1.2 Actualizar código en el VPS antes de desplegar

```bash
cd /opt/chalanpro
git fetch origin
git checkout main_deploy
git pull origin main_deploy
git log --oneline -5
git status
```

O usar directamente:

```bash
sudo /opt/chalanpro/scripts/deploy-vps.sh
```

### 4.1.3 Verificar estado del repositorio

```bash
git status
git log -1
git fetch origin
git diff main_deploy origin/main_deploy
git log --oneline -10
git remote -v
```

### 4.1.4 Workflow recomendado (VPS)

1. **Antes de desplegar:**

   ```bash
   cd /opt/chalanpro
   git fetch origin
   git status
   git log HEAD..origin/main_deploy
   ```

2. **Actualizar rama de despliegue:**

   ```bash
   git checkout main_deploy
   git pull origin main_deploy
   ```

3. **Desplegar:**

   ```bash
   sudo /opt/chalanpro/scripts/deploy-vps.sh
   ```

4. **Verificar:**
   ```bash
   docker compose ps
   docker compose logs -f backend
   ```

---

## 4.2 Staging ligero (mismo VPS)

Entorno **ligero** y aislado en el mismo VPS de producción (Hostinger KVM). Prioridad absoluta: **Production** (`/opt/chalanpro`). Staging no comparte DB, Redis, media, `SECRET_KEY` ni volúmenes con prod.

| | Production | Staging |
|--|------------|---------|
| Path | `/opt/chalanpro` | `/opt/chalanpro-stage` |
| Rama | `main_deploy` | `develop` |
| Compose | `docker-compose.yml` | `docker-compose.staging.yml` (`-p chalanpro_stage`) |
| Dominios | `*.jobrhythm.net` | `stage` / `api.stage` / `*.stage.jobrhythm.net` |
| Daphne | ×2 | ×1 + `mem_limit` |
| Nginx | único en host (80/443) | bloques en `nginx/staging.conf` (antes del wildcard prod) |

**Aislamiento y borde:** red Docker externa `jr_proxy` (alias `stage_backend`); Postgres stage en `127.0.0.1:5433`. Banner STAGING + `X-Robots-Tag: noindex`. Stripe **test**; SMTP puede compartirse con prod (solo emails de prueba).

**Acceso a la UI de Staging (dos capas):**

1. **Basic Auth Nginx** (popup del navegador, antes de la app) — operador:
   - Usuario: `stageops`
   - Contraseña: `/root/.jobrhythm/stage-basic-auth.txt` en el VPS (`password=…`; htpasswd en `/etc/nginx/stage.htpasswd`)
   - Protege el HTML de `stage` / `*.stage` (y `api.stage` salvo health). **`/api/` y `/ws/` van sin Basic Auth** (JWT) para que un 401 de Django no reabra el popup del navegador.
2. **Login JobRhythm** (formulario SPA), tenant demo:
   - URL: `https://demo.stage.jobrhythm.net/login/`
   - Usuario app: `demo_admin` (schema `demo`; email tenant = `demo@stage.jobrhythm.net`)
   - Admin Django public: `https://api.stage.jobrhythm.net/admin/` → `stage_admin`

**On-demand:**

```bash
sudo /opt/chalanpro-stage/scripts/staging-up.sh
sudo /opt/chalanpro-stage/scripts/staging-down.sh
sudo /opt/chalanpro-stage/scripts/deploy-staging.sh   # --no-pull / --no-build / --no-migrate
sudo /opt/jobrhythm-agent/bin/stage-status.sh         # o: sudo -u jragent sudo -n …
```

**URLs útiles:** `https://stage.jobrhythm.net/`, `https://api.stage.jobrhythm.net/api/health/`, tenant demo `https://demo.stage.jobrhythm.net/`.

**Agente Telegram ↔ Codex (VPS):** workspace `/opt/chalanpro-workspace` (`develop`); gateway `/opt/jobrhythm-agent` (user `jragent`, sin Docker socket); deploys stage solo vía sudoers allowlisted. Config: `/opt/jobrhythm-agent/config/agent.env`. Runbook: [README_TELEGRAM_AGENT.md](./README_TELEGRAM_AGENT.md) y `/opt/jobrhythm-agent/README.md`.

Runbook Staging: [README_STAGING.md](./README_STAGING.md). Diseño: [README_STAGING_IMPLEMENTATION_PLAN.md](./README_STAGING_IMPLEMENTATION_PLAN.md).

---

## 5. Host y Credenciales PostgreSQL

## 5. Host y Credenciales PostgreSQL

> **Secretos:** contraseña y URL completas en `envs/postgres.env` (`POSTGRES_PASSWORD`, `POSTGRES_USER`) y `envs/backend.env` (`DATABASE_URL`). Ver [§6.6](#66-política-de-secretos-en-documentación).

### 5.1 Información de Conexión

| Parámetro              | Valor                                                   |
| ---------------------- | ------------------------------------------------------- |
| **Host**               | `localhost` / servicio Docker `postgres` (desde el VPS) |
| **Puerto**             | `5432`                                                  |
| **Base de Datos**      | `chalanpro`                                             |
| **Usuario**            | `chalanpro_user` (ver `envs/postgres.env`)              |
| **Contraseña**         | Ver `envs/postgres.env` → `POSTGRES_PASSWORD`           |
| **Schema por Defecto** | `public` (para gestión de tenants)                      |

### 5.2 Conexión desde el Servidor

```bash
# Usando psql (si está instalado en el host)
psql -h localhost -p 5432 -U chalanpro_user -d chalanpro

# Usando Docker
docker compose exec postgres psql -U chalanpro_user -d chalanpro
```

### 5.3 Conexión Externa (desde otra máquina)

**Requisitos:**

- Preferir **túnel SSH** (ver `DEVOPS.md`); evitar exponer PostgreSQL a Internet.
- Si aplica acceso externo: IP del VPS en hPanel → VPS (no documentar aquí).

```bash
# Túnel SSH (recomendado) — host según tu ~/.ssh/config
ssh -L 5432:127.0.0.1:5432 <alias-vps>
psql -h localhost -p 5432 -U chalanpro_user -d chalanpro
```

### 5.4 Conexión desde pgAdmin

**URL:** `127.0.0.1:5050` en el VPS. Entrar con túnel SSH (`ssh -L 5050:127.0.0.1:5050`). No está publicado en la interfaz pública.

**Credenciales pgAdmin:** ver `envs/pgadmin.env` (`PGADMIN_DEFAULT_EMAIL`, `PGADMIN_DEFAULT_PASSWORD`).

**Configuración del servidor en pgAdmin:**

- **Name:** Chalan-Pro Production
- **Host:** `postgres` (nombre del servicio Docker) o `172.x.x.x` (IP del contenedor)
- **Port:** `5432`
- **Maintenance database:** `chalanpro`
- **Username:** `chalanpro_user` (ver `envs/postgres.env`)
- **Password:** ver `envs/postgres.env` → `POSTGRES_PASSWORD`

---

## 6. Seguridad del Servidor

### 6.1 Estado Actual de Seguridad

| Aspecto                  | Estado                  | Nivel | Notas                                                                              |
| ------------------------ | ----------------------- | ----- | ---------------------------------------------------------------------------------- |
| **HTTPS/SSL**            | ✅ Activo               | Alto  | Certificados Let's Encrypt, renovación automática                                  |
| **Firewall**             | ⚠️ Parcial              | Medio | Solo puertos 80, 443, 5432, 5050 abiertos                                          |
| **Autenticación Django** | ✅ Activo               | Alto  | JWT tenant-bound, cookie HttpOnly, refresh solo mismo origen, WebSocket con ticket |
| **ALLOWED_HOSTS**        | ✅ Dinámico             | Alto  | Actualización automática vía middleware                                            |
| **CSRF Protection**      | ✅ Dinámico             | Alto  | Actualización automática vía middleware                                            |
| **DEBUG Mode**           | ✅ Deshabilitado        | Alto  | `DEBUG=False` en producción                                                        |
| **Secret Keys**          | ✅ Variables de entorno | Alto  | No hardcodeadas en código                                                          |
| **PostgreSQL Acceso**    | ⚠️ Expuesto             | Medio | Puerto 5432 abierto (considerar restringir)                                        |
| **pgAdmin Acceso**       | ✅ Localhost            | Alto  | `127.0.0.1:5050` en compose; entrar por túnel SSH                                  |
| **Headers de Seguridad** | ✅ Configurados         | Alto  | HSTS, X-Frame-Options, X-Content-Type-Options                                      |
| **Backups Automáticos**  | ❌ No configurado       | Bajo  | Requiere configuración de cron job                                                 |

### 6.2 Mejoras Recomendadas

#### 🔴 Prioridad Alta

1. **Restringir Acceso a PostgreSQL:**

   ```bash
   # Cerrar puerto 5432 al público
   # Usar solo conexiones internas de Docker o túnel SSH
   # Editar docker-compose.yml: remover "5432:5432" de ports
   ```

2. **pgAdmin:** el compose ya publica solo `127.0.0.1:5050`. Tras el despliegue, entrar por túnel SSH. Si el firewall del VPS sigue abriendo 5050 hacia fuera, cerrar esa regla.

3. **Configurar Backups Automáticos:**
   ```bash
   # Agregar a crontab
   0 2 * * * docker compose -f /opt/chalanpro/docker-compose.yml exec -T postgres pg_dump -U chalanpro_user chalanpro > /opt/chalanpro/backups/backup_$(date +\%Y\%m\%d).sql
   ```

#### 🟡 Prioridad Media

4. **Configurar Fail2Ban:**
   - Proteger contra ataques de fuerza bruta
   - Bloquear IPs después de intentos fallidos

5. **Monitoreo y Alertas:**
   - Configurar logs centralizados
   - Alertas por errores críticos
   - Monitoreo de recursos (CPU, RAM, disco)

6. **Rate Limiting:**
   - ~~Limitar requests por IP en Nginx~~ ✅ Implementado en onboarding (ver [6.5](#65-remediación-de-seguridad--onboarding-público))
   - ~~Proteger endpoints de API contra abuso~~ ✅ Throttling DRF + CAPTCHA + verificación de email

#### 🟢 Prioridad Baja

7. **WAF (Web Application Firewall):**
   - Implementar ModSecurity en Nginx
   - Protección adicional contra ataques comunes

8. **Auditoría de Seguridad:**
   - Escaneo de vulnerabilidades periódico
   - Revisión de dependencias (npm audit, pip check)

### 6.3 Configuración Actual de Headers de Seguridad

**Nginx (`nginx/default.conf`):**

```nginx
# Headers configurados
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
```

**Django (`project/settings.py`):**

- `SECURE_SSL_REDIRECT`: Configurado vía Nginx
- `SESSION_COOKIE_SECURE`: `True` (si está configurado)
- `CSRF_COOKIE_SECURE`: `True` (si está configurado)

### 6.4 Checklist de Seguridad

- [x] HTTPS habilitado y forzado
- [x] Certificados SSL válidos y renovación automática
- [x] DEBUG=False en producción
- [x] Secret keys en variables de entorno
- [x] ALLOWED_HOSTS configurado
- [x] CSRF protection activo
- [x] Headers de seguridad en Nginx
- [ ] PostgreSQL no expuesto públicamente
- [ ] pgAdmin protegido o accesible solo vía SSH
- [ ] Backups automáticos configurados
- [ ] Fail2Ban configurado
- [ ] Monitoreo y alertas activos
- [x] Rate limiting en onboarding (DRF + Nginx + CAPTCHA + verificación email — ver [6.5](#65-remediación-de-seguridad--onboarding-público))

### 6.5 Remediación de seguridad — Onboarding público

**Hallazgo auditado:** onboarding público (`POST /api/onboarding/`) permitía creación ilimitada de tenants sin rate limit (severidad **High**).  
**Fecha de remediación:** 2025-06-02.  
**Archivos principales:** `app/tenants/throttles.py`, `app/tenants/views.py`, `app/tenants/services/`, `nginx/default.conf`, `nginx/default.dev.conf`, frontend onboarding (`TurnstileWidget.vue`, `OnboardingVerifyView.vue`).

#### Remediation Applied

##### 1. DRF throttling (capa aplicación)

Throttling de Django REST Framework en el endpoint público de onboarding:

| Scope                                 | Límite por defecto | Variable de entorno             |
| ------------------------------------- | ------------------ | ------------------------------- |
| IP (`onboarding_create_ip`)           | 5 POST/hora        | `ONBOARDING_THROTTLE_IP`        |
| Email (`onboarding_create_email`)     | 3 POST/día         | `ONBOARDING_THROTTLE_EMAIL`     |
| Verificación (`onboarding_verify_ip`) | 20 POST/hora       | `ONBOARDING_VERIFY_THROTTLE_IP` |

- Clases: `OnboardingCreateIPThrottle`, `OnboardingCreateEmailThrottle`, `OnboardingVerifyIPThrottle` (`app/tenants/throttles.py`).
- Respuesta ante exceso: **HTTP 429** antes de ejecutar lógica pesada (sin crear schema).
- La IP se toma de `X-Forwarded-For` (Nginx como reverse proxy).
- Auditoría: log `onboarding_rate_limited scope=... ip=...`.

Configuración en `app/project/settings.py` → `REST_FRAMEWORK['DEFAULT_THROTTLE_RATES']`.

##### 2. Nginx `limit_req` (capa borde)

Protección adicional en Nginx para rutas de creación de tenant (filtro grueso anti-ráfaga):

```nginx
# nginx/default.conf y nginx/default.dev.conf (contexto http)
limit_req_zone $binary_remote_addr zone=onboarding_create:10m rate=1r/m;
limit_req_status 429;

# Location específica (antes del location /api/ genérico)
location ~ ^/api/onboarding(/create-tenant/)?$ {
    limit_req zone=onboarding_create burst=0 nodelay;
    proxy_pass http://backend:8000;
    ...
}
```

- **Nota:** Nginx solo admite `r/s` y `r/m` (no `r/h`); `1r/m` complementa el throttling fino de DRF (`5/hour`).
- Aplica en bloques que proxyan `/api/onboarding/` hacia el backend (`api.jobrhythm.net`, `jobrhythm.net`, subdominios `*.jobrhythm.net`).
- Tras cambiar Nginx en VPS: `docker compose restart nginx`.

##### 3. CAPTCHA — Cloudflare Turnstile

Verificación server-side antes de aceptar una solicitud de onboarding:

| Componente                | Ubicación                                                       |
| ------------------------- | --------------------------------------------------------------- |
| Verificación backend      | `app/tenants/services/captcha.py`                               |
| Widget frontend           | `app/vuefrontend/src/components/onboarding/TurnstileWidget.vue` |
| Config pública (site key) | `GET /api/onboarding/config/`                                   |

**Cómo obtener las claves Turnstile**

1. Entrar en [Cloudflare Dashboard](https://dash.cloudflare.com/) → **Turnstile**.
2. **Add site** → nombre (ej. `JobRhythm Onboarding`), dominios (`jobrhythm.net`, `getjobrhythm.com`, `localhost` en dev).
3. Elegir widget (recomendado: **Managed**).
4. Copiar **Site Key** (pública, va al frontend vía API) y **Secret Key** (solo backend).

**Configuración en el VPS** (`envs/backend.env` o variables del contenedor backend):

```bash
TURNSTILE_SITE_KEY=<site-key-de-cloudflare>
TURNSTILE_SECRET_KEY=<secret-key-de-cloudflare>
```

**Desarrollo local** (`envs/backend.dev.env`) — claves de prueba de Cloudflare (siempre pasan):

```bash
TURNSTILE_SITE_KEY=1x00000000000000000000AA
TURNSTILE_SECRET_KEY=1x0000000000000000000000000000000AA
```

- El frontend obtiene la site key con `GET /api/onboarding/config/` al cargar el wizard.
- El token se envía en `POST /api/onboarding/` como `turnstile_token` / `cf_turnstile_response`.
- Si `TURNSTILE_SECRET_KEY` no está configurada y `DEBUG=True`, el backend omite la verificación (solo desarrollo).

##### 4. Verificación de email antes de crear el schema

Flujo en **dos pasos** — el schema PostgreSQL y las migraciones **no** se ejecutan hasta confirmar el email:

| Paso | Endpoint                       | Acción                                                                                   |
| ---- | ------------------------------ | ---------------------------------------------------------------------------------------- |
| 1    | `POST /api/onboarding/`        | Valida datos + CAPTCHA → guarda `OnboardingPendingRegistration` → envía email con enlace |
| 2    | `POST /api/onboarding/verify/` | Valida token UUID → provisiona tenant (schema, dominio, migraciones, admin)              |

- Modelo: `OnboardingPendingRegistration` (schema `public`, migración `tenants.0006`).
- Enlace del email: `{FRONT_URL}/onboarding/verify?token=<uuid>` (vista `OnboardingVerifyView.vue`).
- Expiración del token: `ONBOARDING_VERIFY_EXPIRY_HOURS` (default **24** horas).
- Requiere SMTP configurado (`EMAIL_HOST_PASSWORD`) en producción.
- En `DEBUG` sin SMTP, la API devuelve `debug_verify_url` para pruebas locales.

**Variables relacionadas:**

```bash
ONBOARDING_VERIFY_EXPIRY_HOURS=24
FRONT_URL=https://jobrhythm.net   # base del enlace de verificación
```

**Despliegue tras este cambio:**

```bash
# VPS — schema public (modelo pending)
docker compose exec backend python manage.py migrate_schemas --shared

docker compose restart backend nginx
# Rebuild frontend si cambió el wizard / verify view
```

#### Security Impact

| Riesgo mitigado                         | Antes                   | Después                                         |
| --------------------------------------- | ----------------------- | ----------------------------------------------- |
| Creación masiva automatizada de tenants | Ilimitada por IP/email  | Limitada (DRF + Nginx)                          |
| Abuso de CPU/DB/disco por migraciones   | Cada POST creaba schema | Schema solo tras verificar email                |
| Squatting de subdominios                | Posible en volumen      | Coste por intento (CAPTCHA + email + throttles) |
| Bots en formulario público              | Sin fricción            | Turnstile + verificación de buzón               |

**Reducción de severidad:** finding **High** → **mitigado** en la capa de abuso automatizado del onboarding.

#### Potential Side Effects

1. **NAT / oficina compartida:** varios registros legítimos desde la misma IP pública pueden recibir **429** (ajustar `ONBOARDING_THROTTLE_IP` si hace falta).
2. **Nginx `1r/m`:** un segundo `POST /api/onboarding/` en menos de 1 minuto desde la misma IP puede ser rechazado en el borde (antes de llegar a Django).
3. **Cache DRF por worker:** con varios workers Daphne, el límite efectivo por IP puede ser mayor por proceso; Nginx compensa en producción.
4. **Verificación de email obligatoria:** el usuario debe abrir el enlace del correo; sin SMTP en producción el onboarding no completa el flujo.
5. **`FRONT_URL` incorrecto:** el enlace del email apuntará al host equivocado — verificar en `envs/backend.env` del VPS.
6. **Turnstile en producción:** sin claves reales de Cloudflare, el CAPTCHA fallará (`TURNSTILE_SITE_KEY` / `TURNSTILE_SECRET_KEY` obligatorias con `DEBUG=False`).

### 6.6 Política de secretos en documentación

**Regla:** este repositorio **no** debe contener contraseñas, claves API, tokens ni valores que permitan acceso a producción. La documentación solo nombra **variables** y **rutas** bajo `envs/` (archivos reales en `.gitignore`; plantillas en `*.example.env`).

| Tipo de secreto             | Dónde configurarlo                                         | No documentar en markdown                             |
| --------------------------- | ---------------------------------------------------------- | ----------------------------------------------------- |
| PostgreSQL                  | `envs/postgres.env` → `POSTGRES_PASSWORD`, `POSTGRES_USER` | Contraseñas, URLs con password embebida               |
| Django / DB URL             | `envs/backend.env` → `DATABASE_URL`, `DJANGO_SECRET_KEY`   | Secret key, connection strings completos              |
| Admin Django                | `createsuperuser` en VPS o gestión interna                 | Usuario/contraseña de superuser                       |
| pgAdmin                     | `envs/pgadmin.env`                                         | Email/contraseña de pgAdmin                           |
| SMTP / onboarding           | `envs/backend.env` → `EMAIL_*`                             | Contraseñas de buzón                                  |
| Stripe                      | `envs/backend.env` → `STRIPE_*`                            | Cualquier `sk_…`, `pk_…`, `whsec_…` real o de ejemplo |
| Turnstile                   | `envs/backend.env` → `TURNSTILE_*`                         | Secret key (site key pública solo vía API config)     |
| Hostinger API (certbot DNS) | `/root/.hostinger-api-token` en el VPS (`chmod 600`)       | Token en Git o markdown                               |
| IP / SSH del VPS            | hPanel → VPS → detalles; alias en `~/.ssh/config`          | IP fija repetida como credencial; contraseñas SSH     |

En tablas DNS de este documento, `<IP-VPS>` significa la IP pública actual del VPS en Hostinger (consultar panel, no commitear si cambia de servidor).

---

## 7. URLs del Sistema

### 7.1 URLs de Producción

| Servicio               | URL                                                | Descripción                      |
| ---------------------- | -------------------------------------------------- | -------------------------------- |
| **Frontend Principal** | `https://jobrhythm.net`                            | Frontend Vue.js (público)        |
| **Frontend (www)**     | `https://www.jobrhythm.net`                        | Frontend Vue.js (www)            |
| **Onboarding**         | `https://www.jobrhythm.net/onboarding`             | Formulario de creación de tenant |
| **API REST**           | `https://api.jobrhythm.net/api/`                   | API REST de Django               |
| **Health (probe)**     | `https://api.jobrhythm.net/api/health/`            | Liveness liviano (Docker + Better Stack) |
| **Admin Django**       | `https://api.jobrhythm.net/admin/`                 | Panel de administración          |
| **Tenant Login**       | `https://{tenant}.jobrhythm.net/login/`            | Login de tenant específico       |
| **Landing**            | `https://getjobrhythm.com`                         | Web de marketing                 |
| **pgAdmin**            | Túnel SSH → puerto `5050` (ver `envs/pgadmin.env`) | Interfaz web de PostgreSQL       |

**Ejemplo tenant Phoenix (schema `phoenix_electric_and_air_llc`):**

| URL                                    | Uso                                                |
| -------------------------------------- | -------------------------------------------------- |
| `https://phoenix.jobrhythm.net/`       | Dominio primario SaaS (producción)                 |
| `https://phoenix.jobrhythm.net/login/` | Login del tenant                                   |
| `https://phoenix.jobrithm.net/`        | Legacy → 301 a `phoenix.jobrhythm.net` (Nginx VPS) |

### 7.2 Dominios legacy y redirecciones 301

Los dominios antiguos **no sirven la aplicación**; Nginx en el VPS (`nginx/legacy-redirects.conf`) responde solo con **301** hacia JobRhythm:

| Origen (inhabilitado)                            | Destino                        |
| ------------------------------------------------ | ------------------------------ |
| `getjobrithm.com`, `www`                         | `getjobrhythm.com`             |
| `jobrithm.net`, `www`, `api`, `*.jobrithm.net`   | equivalente en `jobrhythm.net` |
| `chalanpro.net`, `www`, `api`, `*.chalanpro.net` | equivalente en `jobrhythm.net` |
| `chalanpro.com`, `www`                           | `getjobrhythm.com`             |

Verificación rápida:

```bash
curl -sI https://getjobrithm.com/ | grep -i location
# location: https://getjobrhythm.com/

curl -sI https://phoenix.jobrithm.net/login/ | grep -i location
# location: https://phoenix.jobrhythm.net/login/
```

### 7.3 Dominios personalizados de clientes (fuera de `*.jobrhythm.net`)

Algunos clientes conservan un **dominio propio** (registro/DNS en otro proveedor) que debe terminar en su subdominio JobRhythm.

**Caso verificado: Phoenix Electric and Air — `phoenixelectricandair.net`**

| Comprobación                    | Resultado (2026-05-25)                                                                                                                           |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| DNS `phoenixelectricandair.net` | `160.153.175.22` (no apunta al VPS JobRhythm `<IP-VPS>`)                                                                                         |
| Cadena HTTPS completa           | **Sí llega a** `https://phoenix.jobrhythm.net/` con **200**                                                                                      |
| Paso 1                          | `https://phoenixelectricandair.net/` → **301** → `https://phoenix.jobrithm.net/` (redirección configurada en el hosting del dominio del cliente) |
| Paso 2                          | `https://phoenix.jobrithm.net/` → **301** → `https://phoenix.jobrhythm.net/` (Nginx legacy en VPS)                                               |
| Destino final                   | `https://phoenix.jobrhythm.net/` — tenant `phoenix_electric_and_air_llc`, dominio primario en BD: `phoenix.jobrhythm.net`                        |

```bash
curl -sI -L -o /dev/null -w "%{url_effective}\n" https://phoenixelectricandair.net/
# https://phoenix.jobrhythm.net/
```

**Recomendación (un solo salto 301):** en el panel DNS del dominio del cliente, apuntar `phoenixelectricandair.net` (y `www`) con registro **A** a `<IP-VPS>` y añadir en el VPS un bloque Nginx que haga `return 301 https://phoenix.jobrhythm.net$request_uri;` (requiere certificado SSL para ese host, p. ej. certbot). Mientras el DNS siga en otra IP, el primer 301 seguirá gestionándose fuera del VPS.

### 7.4 Credenciales de Acceso

> **Política:** no documentar contraseñas en markdown. Usar solo `envs/` en el VPS (ver [§6.6](#66-política-de-secretos-en-documentación)).

**Admin Django:**

- **URL:** `https://api.jobrhythm.net/admin/`
- **Usuario / contraseña:** gestionar en el VPS (`createsuperuser` o variables en `envs/backend.env` si aplica)

**pgAdmin:**

- **Acceso:** puerto `5050` (restringir por firewall o túnel SSH)
- **Credenciales:** `envs/pgadmin.env`

### 7.5 Post-migración JobRhythm

Checklist:

- [x] Redirecciones 301 Nginx: dominios legacy → `jobrhythm.net` / `getjobrhythm.com` (`nginx/legacy-redirects.conf`).
- [x] Wildcard SSL `*.jobrhythm.net` (`/etc/letsencrypt/live/jobrhythm.net-0001/`).
- [x] `TENANT_BASE_DOMAIN=jobrhythm.net` en `envs/backend.env` (recrear backend tras cambiar env: `docker compose up -d --force-recreate backend`).
- [ ] Confirmar operación estable en producción (login tenants, onboarding, API, correo).
- [ ] Opcional: DNS de dominios de cliente (ej. `phoenixelectricandair.net`) → VPS para un único 301 directo a `*.jobrhythm.net`.
- [x] Renovar wildcard: `renew_wildcard_certbot_auto_domain.sh --domain jobrhythm.net` + `certbot.timer` con `EnvironmentFile=/root/.hostinger-api.env` + cron día 1 (nov 2026).

---

## 8. Comandos Útiles Adicionales

### 8.1 Gestión de Contenedores

```bash
# Ver estado de todos los contenedores
docker compose ps

# Ver logs en tiempo real
docker compose logs -f

# Ver logs de un servicio específico
docker compose logs -f backend
docker compose logs -f nginx

# Reiniciar un servicio
docker compose restart backend
docker compose restart nginx

# Detener todos los servicios
docker compose down

# Iniciar todos los servicios
docker compose up -d

# Reconstruir un servicio específico
docker compose up -d --build backend
```

### 8.2 Django Management

```bash
# Ejecutar migraciones en todos los schemas
docker compose exec backend python manage.py migrate_schemas

# Ejecutar migraciones en un schema específico
docker compose exec backend python manage.py migrate_schemas --schema public
docker compose exec backend python manage.py migrate_schemas --schema chalan-onboarding

# Crear superusuario (schema público)
docker compose exec backend python manage.py createsuperuser

# Shell de Django
docker compose exec backend python manage.py shell

# Recopilar archivos estáticos
docker compose exec backend python manage.py collectstatic --noinput
```

### 8.3 Certificados SSL

```bash
# Verificar renovación de certificados (dry-run)
sudo certbot renew --dry-run

# Renovar certificados manualmente
sudo certbot renew

# Reiniciar Nginx después de renovar
docker compose restart nginx

# Ver certificados instalados
sudo certbot certificates
```

---

## 9. Inventory Master Data Setup

### 9.1 Resumen de la Implementación

El sistema de **Inventory Master Data Setup** permite a los administradores de tenants importar datos maestros de inventario de forma opcional y controlada. Esta funcionalidad fue implementada para permitir que cada tenant decida cuándo y si desea cargar los datos maestros iniciales de productos, marcas, categorías, unidades, tipos de precio, almacenes y precios de productos.

**Características principales:**

- ✅ Importación opcional y controlada por el administrador del tenant
- ✅ Descarga de archivo Excel pre-generado con todos los datos maestros
- ✅ **Imágenes de productos**: se importan desde `appinventory/fixtures/media/products/{product_id}/{brand_id}/` y se crean registros `ProductImage` tras el loaddata
- ✅ Bloqueo de doble importación mediante flag `seed_inventory_done`
- ✅ Operación transaccional (si falla, no se guarda nada parcial)
- ✅ Reseteo automático de secuencias de base de datos después de la importación
- ✅ Acceso desde el menú "Configuration" del NavbarComponent
- ✅ Interfaz en inglés con estilos consistentes del sistema

### 9.2 Componentes del Sistema

#### Backend (Django)

**Modelo Tenant (`tenants/models.py`):**

- Campo `seed_inventory_done`: BooleanField que indica si los datos maestros han sido importados para el tenant.

**Vistas API (`appinventory/views.py`):**

- `InventoryMasterDataPreviewAPIView` (GET `/api/master-data/preview/`): Verifica el estado de `seed_inventory_done` y devuelve información sobre si los datos ya fueron importados.
- `InventoryMasterDataExcelDownloadAPIView` (GET `/api/master-data/excel/`): Sirve el archivo Excel pre-generado desde `appinventory/static/appinventory/masters_inventory.xlsx`.
- `InventoryMasterDataImportAPIView` (POST `/api/master-data/import/`): Copia el repo de imágenes (`fixtures/media/products/`) a `MEDIA_ROOT/products/` (preserva subcarpetas), carga `masters_inventory.json` **sin** entradas ProductImage, luego `appschedule/fixtures/masters_absence_reason.json`, opcionalmente `masters_transaction_favorite.json` si `include_favorites=true` (reasigna `created_by` al usuario del request), luego inyecta `masters_productimage.json` (ProductImage con FK a `product`). Si no existe ese fixture de imágenes, crea ProductImage desde `MEDIA_ROOT/products/`. Resetea secuencias y marca `seed_inventory_done=True`. Fuente canónica: tenant **division16** (`tenant_id=division16_llc_001`).

**Management Command (`appinventory/management/commands/generate_masters_inventory_excel.py`):**

- Genera el archivo Excel `masters_inventory.xlsx` desde el fixture JSON `masters_inventory.json`.
- Crea hojas separadas para cada modelo: Categorías de Unidades, Unidades de Medida, Almacenes, Categorías de Productos, Marcas, Tipos de Precio, Productos, y Precios de Productos.
- Guarda el archivo en `appinventory/static/appinventory/masters_inventory.xlsx` para su descarga.

**Fixture de Datos (`appinventory/fixtures/masters_inventory.json`):**

- Archivo JSON con todos los datos maestros de inventario.
- Incluye: UnitCategory, UnitOfMeasure, Warehouse, ProductCategory, ProductBrand, PriceType, Product, ProductPrice. **Product debe incluir el campo FK `brand`** (ej. `"brand": 1`). Si falta, el backend **inyecta en memoria** el primer ProductBrand del fixture. Ya no existe el modelo intermedio `ProductBrandAssignment`. En la importación se omiten las entradas ProductImage del maestro (van en `masters_productimage.json`).
- **Fuente canónica:** regenerar desde schema **`division16`** (`tenant_id=division16_llc_001`).
- **Warehouse con `truck_id`:** En la importación se anula `truck` para evitar la FK `crewsapp_truck` (no existe en el tenant destino). Los warehouses móviles quedan como almacenes normales.

**Fixture de Absence Reasons (`appschedule/fixtures/masters_absence_reason.json`):**

- Fixture **aparte** (mismo patrón que `masters_document_type.json`). Se carga en Inventory Master Data Setup junto con el inventario.
- Se regenera con `generate_masters_inventory_fixture` desde `division16`.

**Fixture de Document Types + Statuses (`apptransactions/fixtures/masters_document_type.json`):**

- Contiene `DocumentType` + `DocumentStatus` desde `division16` (**sin MR**; MR lo siembra la migración 0008).
- Se regenera con: `python manage.py generate_masters_document_type_fixture` (default schema `division16`).
- **Carga:** `seed_tenant_document_masters()` (por `type_code`, no `loaddata`/PKs). Se dispara en `post_schema_sync` al crear el tenant y de nuevo en onboarding (idempotente). Reparar un tenant: `python manage.py seed_masters_document_type --schema <schema>`.
- Nota: `manage.py create_tenant` de **django-tenants** sombrea el comando custom en `tenants/`; el seed no depende de ese Command.

**Fixture de Import Favorites (`apptransactions/fixtures/masters_transaction_favorite.json`):**

- Contiene `TransactionFavorite` activos desde `division16`.
- Se regenera con `generate_masters_inventory_fixture`.
- En `/inventory-master-data-setup` es **opcional** (checkbox). Al importar se reasigna `created_by` al usuario que ejecuta el import.

**Fixture de imágenes de productos (`appinventory/fixtures/masters_productimage.json`):**

- Se carga **después** de `masters_inventory.json`. Contiene solo ProductImage con FK a **`product`** (sin `assignment`).
- Se genera con: `python manage.py generate_masters_productimage_fixture` (default schema `division16`).

**Repo de imágenes a importar (`appinventory/fixtures/media/products/`):**

- Copia de los archivos referenciados por `ProductImage.image` (ruta relativa preservada, p. ej. `{product_id}/{brand_id}/*.jpg`).
- Se copia a `MEDIA_ROOT/products/` **antes** del loaddata de `masters_productimage.json`.
- Se actualiza desde el tenant **Division16 LLC** (`schema division16`) con: `python manage.py export_fixture_product_images` (o como parte de `generate_masters_inventory_fixture`).
- Cada tenant que hace Inventory Master Data Setup recibe productos e imágenes desde ese repo + fixtures.

**Dónde se guardan las imágenes de productos (ubicación en runtime):**

- **Ruta física:** `MEDIA_ROOT/products/...` según el ImageField (ej. `products/42/60/20261029_002826_imagen.jpg`). Nuevas subidas usan `products/{product_id}/{timestamp}_{nombre}.{ext}`.
- **En Docker:** `/app/media/products/` (volumen `media_volume` montado en el contenedor backend).
- **En local:** `app/media/products/` (según `MEDIA_ROOT = BASE_DIR / 'media'` en `settings.py`).
- **URL pública:** `/media/` (configurada en `MEDIA_URL`).

#### Frontend (Vue.js)

**Componente (`vuefrontend/src/components/inventory/InventoryMasterDataSetup.vue`):**

- Componente regular (no modal) con estilos del sistema.
- Funcionalidades:
  - Descarga del archivo Excel pre-generado
  - Vista previa del estado de importación (`seedDone`)
  - Confirmación de importación con SweetAlert2
  - Bloqueo de importación si ya se realizó (`seedDone === true`)
  - Indicadores de carga y mensajes de estado

**Vista (`vuefrontend/src/views/InventoryMasterDataSetupView.vue`):**

- Vista dedicada que contiene el componente `InventoryMasterDataSetup`.

**Router (`vuefrontend/src/router/index.js`):**

- Ruta `/inventory-master-data-setup` que apunta a `InventoryMasterDataSetupView`.

**Navbar (`vuefrontend/src/components/layout/NavbarComponent.vue`):**

- Opción "Inventory Master Data Setup" en el menú desplegable "Configuration".

### 9.3 Flujo de Uso

1. **Acceso:**
   - El administrador del tenant accede a "Configuration" → "Inventory Master Data Setup" desde el NavbarComponent.

2. **Estado Inicial:**
   - El componente carga el estado de `seed_inventory_done` desde `/api/master-data/preview/`.
   - Si `seedDone === false`, muestra opciones para descargar e importar.
   - Si `seedDone === true`, muestra "Inventory masters imported" y deshabilita la importación.

3. **Descarga del Excel:**
   - El administrador hace clic en "Download Excel File".
   - El sistema descarga `masters_inventory.xlsx` desde `/api/master-data/excel/`.
   - El archivo contiene todas las hojas con los datos maestros.

4. **Revisión:**
   - El administrador puede revisar y ajustar precios en el Excel descargado (opcional, offline).

5. **Importación:**
   - El administrador hace clic en "Import Masters into My Tenant".
   - Se muestra una confirmación con SweetAlert2.
   - Al confirmar, se envía POST a `/api/master-data/import/`.
   - El backend:
     - Copia el repo de imágenes `appinventory/fixtures/media/products/` a `MEDIA_ROOT/products/` (en Docker: media_volume en `/app/media`)
     - Carga `masters_inventory.json` sin entradas ProductImage (adapta `brands` → `brand` si hace falta)
     - Carga `masters_absence_reason.json` (fixture aparte) si existe
     - Carga `masters_productimage.json` (ProductImage con FK a `product`). Si no existe, crea ProductImage desde `MEDIA_ROOT/products/{product_id}/`
     - Resetea las secuencias de las tablas (incl. `appinventory_productimage`)
     - Marca `seed_inventory_done=True` en el tenant
     - Confirma la transacción
   - Si hay error, la transacción se revierte y `seed_inventory_done` permanece `False`.
   - La respuesta puede incluir `images_copied` (archivos copiados desde repo) e `images_synced` (registros ProductImage creados).

6. **Post-Importación:**
   - Después de la importación exitosa, el componente muestra "Inventory masters imported".
   - La opción de importar queda deshabilitada.

### 9.4 Comandos de Gestión

**Regenerar fixtures maestros desde division16 (recomendado):**

```bash
# Local (ubuntu-house): genera masters_inventory.json + exporta media +
# masters_productimage.json + masters_inventory.xlsx
docker compose -f docker-compose.dev.yml exec backend python manage.py generate_masters_inventory_fixture

# Equivalente explícito:
docker compose -f docker-compose.dev.yml exec backend python manage.py generate_masters_inventory_fixture \
  --schema division16

# Solo JSON de inventario (sin imágenes ni Excel):
docker compose -f docker-compose.dev.yml exec backend python manage.py generate_masters_inventory_fixture \
  --schema division16 --skip-images --skip-excel
```

**Pasos individuales (si hace falta):**

```bash
# Repo de imágenes → fixtures/media/ (preserva ruta relativa del ImageField)
docker compose -f docker-compose.dev.yml exec backend python manage.py export_fixture_product_images \
  --schema division16

# masters_productimage.json (FK product)
docker compose -f docker-compose.dev.yml exec backend python manage.py generate_masters_productimage_fixture \
  --schema division16

# Excel de revisión offline
docker compose -f docker-compose.dev.yml exec backend python manage.py generate_masters_inventory_excel
# → app/appinventory/static/appinventory/masters_inventory.xlsx
```

**Verificar el estado de un tenant:**

```bash
# Desde el shell de Django
docker compose exec backend python manage.py shell
>>> from tenants.models import Tenant
>>> tenant = Tenant.objects.get(schema_name='nombre-del-tenant')
>>> print(f"Seed done: {tenant.seed_inventory_done}")
```

**Forzar re-importación (solo para desarrollo/testing):**

```bash
# Desde el shell de Django
docker compose exec backend python manage.py shell
>>> from tenants.models import Tenant
>>> tenant = Tenant.objects.get(schema_name='nombre-del-tenant')
>>> tenant.seed_inventory_done = False
>>> tenant.save()
```

**Nota:** El archivo Excel debe regenerarse si se actualiza el fixture `masters_inventory.json`. Ejecutar el comando `generate_masters_inventory_excel` después de cualquier cambio en los datos maestros.

#### 9.4.1 Configuración DocumentType: creates_serialized_items

En el formulario de tipos de documento (**DocTypeForm.vue**, ruta `/document-types`) existe el campo de configuración **"Creates Serialized Items"** (`creates_serialized_items`). Este switch indica que el tipo de documento es el que **crea o registra ítems serializados** (p. ej. **GRN – Goods Receipt Note**). Cuando está activo y Stock Movement es +1 Entry:

- Al guardar un documento de ese tipo que tenga líneas con productos SERIALIZED, se abre el modal **AssetTagAssignmentModal** para asignar números de serie.
- El botón **"Assign Serial Numbers"** en la grilla de líneas solo se muestra para documentos cuyo tipo tiene este flag activo.

El campo incluye **tooltip** (`v-tt` + `data-title`) según las guías del proyecto: _"Document type that creates/registers serialized items; opens the asset tag assignment modal when the document has serialized items (e.g. GRN)"_.

**Después de cambiar el modelo DocumentType o esta configuración:**

1. **Aplicar la migración en todos los schemas/tenants:**

   ```bash
   docker compose exec backend python manage.py migrate_schemas
   ```

2. **Regenerar el fixture maestro de inventario** (si también se actualizan datos maestros de inventario; fuente `division16`):

   ```bash
   docker compose -f docker-compose.dev.yml exec backend python manage.py generate_masters_inventory_fixture \
     --schema division16
   ```

3. **Regenerar el fixture maestro de tipos de documento + Document Statuses** (onboarding / `post_schema_sync`; **sin MR**, que lo siembra la migración):
   ```bash
   docker compose -f docker-compose.dev.yml exec backend \
     python manage.py generate_masters_document_type_fixture --schema division16
   # → app/apptransactions/fixtures/masters_document_type.json
   #    (DocumentType + DocumentStatus; excluye MR)
   # Reparar tenant ya creado sin masters:
   # python manage.py seed_masters_document_type --schema <schema>
   ```

#### 9.4.2 JobRhythm Assistant: intenciones analíticas en DocumentType

**Problema que resuelve:** cada tenant configura sus tipos de transacción con el `type_code` y la descripción que quiera (p. ej. `PINV` vs `PO-INV`). JobRhythm Assistant **no debe depender del string del código** para saber qué es “gasto facturado”, “picking a obra” o “devolución de compra”.

**Solución:** en `DocumentType` existen flags de intención (Nivel 1), independientes del código:

| Campo                          | Intención                  | Uso en Assistant                                                                                               |
| ------------------------------ | -------------------------- | -------------------------------------------------------------------------------------------------------------- |
| `counts_as_net_invoiced_spend` | Net invoiced spending      | Tools de spend (list/sum/by vendor/compare/graph). Suma `Document.total_amount` de docs activos de esos tipos. |
| `counts_as_job_material_issue` | Job / house material issue | Salida a obra (p. ej. picking / PK). Reservado para tools de costo a Work Account.                             |
| `counts_as_purchase_return`    | Purchase return            | Devoluciones a proveedor (p. ej. PRN). **No** se mezcla en el gasto neto facturado.                            |

Reglas de producto:

- El usuario sigue creando tipos libres (código, nombre, flags de stock/compra/venta/obra).
- Las intenciones son una capa analítica: el tenant marca qué tipos cuentan para cada significado.
- `counts_as_net_invoiced_spend` y `counts_as_purchase_return` son **mutuamente excluyentes**.
- **No** usar solo `is_purchase=True` como criterio de spend (eso incluiría PO, GRN, PR, etc.).
- PINV e INIINV pueden compartir flags de inventario; se distinguen porque INIINV **no** se marca como net invoiced spend.

**UI:** en **DocTypeForm.vue** (`/document-types/form`) la sección **JobRhythm Assistant** expone los tres switches. Al crear un tipo nuevo, el formulario puede **sugerir** intenciones según código/flags (p. ej. `PINV`/`PO-INV` → spend; `PK` → job material; `PRN` → return); el usuario confirma o corrige.

**Migración / backfill:** `apptransactions.0006_documenttype_assistant_intentions` añade los campos y rellena aliases conocidos (`PINV`/`PO-INV` → spend, `PK` → job material, `PRN` → return). Aplicar en todos los schemas:

```bash
# Local (ubuntu-house)
docker compose -f docker-compose.dev.yml exec backend python manage.py migrate

# VPS / todos los tenants
docker compose exec backend python manage.py migrate_schemas
```

**Código de referencia:**

- Modelo: `apptransactions.models.DocumentType`
- Helpers: `apptransactions.assistant_intentions`
- Spend QS: `appassistant.services.spend.spend_documents_qs` (filtra por `counts_as_net_invoiced_spend`, no por `type_code='PINV'`)
- Definición canónica del métrico: `appassistant.spend_definition.SPEND_DEFINITION`

#### 9.4.3 Document Status workflows por tipo

Cada tipo maestro puede tener un workflow lineal de `DocumentStatus` (`sequence`, un `is_initial`, un terminal). El flag `uses_status_tracking` queda **OFF** por defecto: los statuses se siembran listos, y el admin los activa en `/document-types` cuando quiera tracking en documentos nuevos. **MR** es protegido (siempre trackea; no se siembra desde este catálogo).

| Tipo | Workflow (codes)                                                  |
| ---- | ----------------------------------------------------------------- |
| PR   | requested → approved → ordered → closed                           |
| PO   | draft → submitted → approved → ordered → closed                   |
| GRN  | draft → received → inspected → posted → closed                    |
| PINV | draft → submitted → approved → posted → closed                    |
| PRN  | draft → approved → returned → closed                              |
| SQ   | draft → sent → accepted → closed                                  |
| SO   | draft → confirmed → allocated → closed                            |
| DN   | draft → packed → shipped → delivered → closed                     |
| INV  | draft → submitted → posted → closed                               |
| CRN  | draft → approved → posted → closed                                |
| PK   | requested → approved → preparing → picked → closed                |
| MR   | requested → approved → preparing → delivered → closed _(sistema)_ |

**Sembrar tenants existentes** (idempotente; no sobrescribe si el tipo ya tiene statuses):

```bash
# Un schema
docker compose -f docker-compose.dev.yml exec backend \
  python manage.py seed_document_status_workflows --schema division16

# Todos los tenants no-public
docker compose -f docker-compose.dev.yml exec backend \
  python manage.py seed_document_status_workflows
```

**UI:** en el formulario del tipo, botón **Apply default workflow** (si no hay statuses). Lista `/document-types` muestra Tracking On/Off y conteo de Statuses. API: `POST /api/document-types/<id>/seed-default-statuses/`.

**Código:** `apptransactions.services.document_status.DEFAULT_DOCUMENT_STATUS_SEEDS`, comando `seed_document_status_workflows`, onboarding/`create_tenant` ya llaman `seed_default_document_statuses()`.

### 9.5 Generar el Fixture JSON de Datos Maestros

**Importante:** Fuente canónica = tenant **Division16 LLC** (`schema_name=division16`, `tenant_id=division16_llc_001`). Desde ahí se regeneran `masters_inventory.json`, `masters_productimage.json`, el repo `fixtures/media/products/`, el Excel y `masters_document_type.json` (DocumentType + DocumentStatus; sin MR). Los nuevos tenants importan esos masters vía `/inventory-master-data-setup`.

**Comando único (recomendado):**

```bash
docker compose -f docker-compose.dev.yml exec backend python manage.py generate_masters_inventory_fixture \
  --schema division16
```

Eso genera, en orden: `masters_inventory.json` → `masters_absence_reason.json` → export de imágenes → `masters_productimage.json` → `masters_inventory.xlsx`.

**Tipos de documento + statuses (onboarding):**

```bash
docker compose -f docker-compose.dev.yml exec backend \
  python manage.py generate_masters_document_type_fixture --schema division16
```

**Alternativa manual con `dumpdata`:**

```bash
# Nota: Warehouse con truck_id se anula en la importación (evita FK crewsapp_truck)
docker compose -f docker-compose.dev.yml exec backend python manage.py tenant_command dumpdata \
  --schema division16 \
  appinventory.UnitCategory \
  appinventory.UnitOfMeasure \
  appinventory.Warehouse \
  appinventory.ProductCategory \
  appinventory.ProductBrand \
  appinventory.PriceType \
  appinventory.Product \
  appinventory.ProductPrice \
  --indent 2 \
  --output /app/appinventory/fixtures/masters_inventory.json

docker compose -f docker-compose.dev.yml exec backend python manage.py export_fixture_product_images \
  --schema division16
docker compose -f docker-compose.dev.yml exec backend python manage.py generate_masters_productimage_fixture \
  --schema division16
docker compose -f docker-compose.dev.yml exec backend python manage.py generate_masters_inventory_excel
```

**Nota:** Cada Product debe llevar FK **`brand`** (ej. `"brand": 60`). Las imágenes van en `masters_productimage.json` con FK a **`product`** (sin `ProductBrandAssignment`). Tras regenerar, los nuevos tenants pueden importar desde Configuration → Inventory Master Data Setup.

-- Productos sin ninguna imagen (schema division16)
SELECT p.id AS product_id,
p.sku AS codigo,
p.name AS nombre
FROM division16.appinventory_product p
LEFT JOIN division16.appinventory_productimage pi ON pi.product_id = p.id
WHERE pi.id IS NULL
AND p.is_active = true
ORDER BY p.sku;

-- Productos activos con marca y sin imagen
SELECT p.id AS product_id,
p.sku AS codigo,
p.name AS nombre,
b.name AS marca
FROM division16.appinventory_product p
LEFT JOIN division16.appinventory_productbrand b ON b.id = p.brand_id
LEFT JOIN division16.appinventory_productimage pi ON pi.product_id = p.id
WHERE pi.id IS NULL
AND p.is_active = true
ORDER BY p.sku;

### 9.6 Workflow: Serialized Items e Inventory Transfers

Reseña de las funcionalidades de **ítems serializados** y **transferencias entre almacenes** y cómo se usan en el flujo operativo.

#### Serialized Items (ítems con número de serie)

- **Objetivo:** Registrar equipos o productos que se rastrean por unidad (número de serie / asset tag), no solo por cantidad.
- **Configuración previa:**
  - En **Inventario → Productos**, el producto debe tener **Tracking mode = Serialized**.
  - En **Transacciones → Tipos de documento** (`/document-types`), el tipo que recibe la mercancía (p. ej. **GRN – Goods Receipt Note**) debe tener activo **"Creates Serialized Items"** y **Stock Movement = +1 Entry**.
- **Flujo típico (compra/entrada):**
  1. Se crea un documento del tipo configurado (ej. GRN) con líneas que incluyen productos SERIALIZED y cantidad.
  2. Al guardar, el sistema crea registros **SerializedItem** por cada unidad y abre el modal **Assign Serial Numbers** para asignar número de serie (y opcionalmente condición, notas).
  3. El usuario puede completar los seriales en ese momento o cerrar el modal y usar después el botón **"Assign Serial Numbers"** en la grilla de líneas del mismo documento (solo visible si el tipo tiene `creates_serialized_items`).
- **Dónde se usa:** Lista de ítems serializados, asignación de tags desde el documento de compra/entrada y seguimiento por almacén y documento de origen.

#### Inventory Transfers (transferencias entre almacenes)

- **Objetivo:** Mover stock (y, cuando aplique, ítems serializados) entre dos almacenes, generando movimientos de salida en origen y entrada en destino.
- **Flujo:**
  1. Desde el menú de inventario se accede a **Inventory Transfers** (o equivalente según la navegación del tenant).
  2. Se crea una transferencia indicando **almacén origen**, **almacén destino**, descripción opcional y las líneas (producto, cantidad y, si el producto es SERIALIZED, qué unidades/seriales se mueven).
  3. Al confirmar, el sistema registra movimientos de inventario (y actualiza `SerializedItem.current_warehouse` cuando corresponde) y el estado de la transferencia queda **Completed** (o **Reverted** si se revierte).
- **API:** CRUD en `/api/inventory-transfers/`; existe además un endpoint de listado para proveedores de datos (`/api/inventory-transfers-provider/`).

En conjunto, **Serialized Items** cubre el registro y trazabilidad por unidad en entradas (p. ej. GRN), y **Inventory Transfers** permite reubicar stock y ítems serializados entre almacenes de forma controlada.

<a id="97-precios-lineas-documento"></a>

### 9.7 Cálculo dinámico de precios en líneas de documento

Esta sección resume **cómo se obtiene y recalcula el precio unitario** en el formulario de transacciones, las **condiciones** de cada camino y **qué endpoints** intervienen. La lógica interactiva vive sobre todo en **`vuefrontend/src/components/transactions/LinesGrid.vue`**, dentro de **`TransactionForm.vue`**; el tipo de documento aporta `is_sales` (venta) y el id del tipo (`document_type_id`).

#### 9.7.1 Modelo de datos relevante (`PriceType` y líneas)

- **`PriceType`** (`appinventory.models`): campo **`pricing_method`** — valores típicos `NONE` (sin precio automático desde costo), **`MARKUP`** o **`MARGIN`**; y **`margin_percent`** (porcentaje 0–100 cuando el método es markup o margen). En validación del modelo, markup/margin requieren porcentaje; margen no puede ser ≥ 100 %.
- En la línea del documento, el frontend lleva **`unit_price`**, **`price_type`**, **`margin_percent`**, **`pricing_rule`** (p. ej. reflejo del método o manualidad), **`price_manually_edited`** y **`_purchase_unit_cost`** (costo por unidad de compra resuelto vía API, no necesariamente persistido igual en backend al guardar).

#### 9.7.2 API: costo de compra (`purchase-cost`)

- **Vista:** `ProductPurchaseCostAPIView` en `appinventory/views.py`.
- **`GET /api/products/<product_id>/purchase-cost/?unit=<unit_id>`** (el parámetro `unit` es opcional).
- Usa **`_purchase_unit_cost_for_product`**: toma registros **`ProductPrice`** con **`is_purchase=True`** y **`is_active=True`**; si se indica **`unit_id`**, prioriza la fila con esa unidad; si no hay coincidencia, devuelve el **primer** precio de compra por `id`.
- **Respuesta:** `unit_cost` (float o `null`) y `unit_id` (unidad con la que se resolvió el costo).

Sirve para alimentar **`_purchase_unit_cost`** en la grilla al cambiar **unidad**, **producto** o **tipo de precio**, antes de aplicar markup/margen sobre el costo.

#### 9.7.3 API: precio predeterminado de catálogo (`default-price`)

- **Vista:** `ProductDefaultPriceAPIView` en `appinventory/views.py`.
- **`GET /api/products/<product_id>/default-price/`** con query params opcionales como **`brand_id`**, **`document_type_id`**.
- Con **`document_type_id`**:
  - Si el tipo es **compra** (`is_purchase`): primer **`ProductPrice`** de compra activo.
  - Si el tipo es **venta** (`is_sales`): precio de venta con **`is_default=True`**; si no existe, primer precio de venta activo.
- **Fallback:** precio con `is_default=True`, luego cualquier precio activo.
- La respuesta incluye **`unit`**, **`unit_price`**, **`price_type`**, datos de marca y **`purchase_unit_cost`** (derivado del costo de compra para la unidad del precio elegido vía `_purchase_unit_cost_for_product`).
- **`unit` como query parameter:** La vista **`ProductDefaultPriceAPIView`** (en la versión descrita aquí) **no utiliza `unit`** en la cadena de consulta para elegir el registro `ProductPrice`. El SPA (`LinesGrid.vue`) puede añadir `unit` igualmente en la URL; ese valor es **transparente para el servidor** hasta que exista soporte explícito. La unidad del JSON de respuesta es la del **`ProductPrice` seleccionado** por tipo de documento y fallbacks del apartado anterior.

#### 9.7.4 Documentos de venta (`is_sales`) vs otros

| Aspecto                                                       | Documento de venta (`is_sales`)                                 | No venta                                                                             |
| ------------------------------------------------------------- | --------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| Columna **Margin %** en grilla                                | Visible y editable según permisos                               | Oculta; no participa en la UX de margen/markup automático desde costo como en ventas |
| Auto-precio desde **costo + PriceType** (`MARKUP` / `MARGIN`) | Activo cuando se cumplen las condiciones del apartado siguiente | No aplica ese flujo desde costo en el mismo modo “venta”                             |
| Sugerencias / hints de pricing                                | Pueden mostrarse (margen/markup/manual)                         | No orientadas al margen de venta desde costo                                         |

#### 9.7.5 Cuándo el precio unitario sale del **costo de compra** (ventas)

En el frontend, una función de **auto-pricing desde costo** solo recalcula **`unit_price`** si **todas** estas condiciones se cumplen (resumen conceptual):

1. El documento es de **venta** (`documentTypeIsSales`).
2. Hay **producto**, **unidad** y **tipo de precio** en la línea.
3. El **`PriceType`** elegido tiene **`pricing_method`** **`MARKUP`** o **`MARGIN`** (no `NONE`).
4. Existe **`_purchase_unit_cost`** **> 0** (tras `purchase-cost`, o información traída por `default-price` cuando aplique).
5. Hay porcentaje usable: **`margin_percent`** en la línea o el **`margin_percent`** del tipo de precio.
6. El usuario **no** dejó la línea en modo **precio editado manualmente** (`price_manually_edited`); la regla de negocio en UI evita sobrescribir un precio que el usuario fijó a mano.

**Fórmulas (mismo criterio que en la UI):** sobre costo **`c`** y porcentaje **`p`**: **markup:** precio ≈ **`c × (1 + p/100)`**; **margen:** precio ≈ **`c / (1 − p/100)`** (con `p < 100`).

Al **cambiar tipo de precio**, el cliente puede **sincronizar** `margin_percent` y `pricing_rule` desde la opción del desplegable (`priceTypesOptions`: `pricing_method`, `margin_percent`).

#### 9.7.6 Cuándo se usa **precio de catálogo** (`default-price`)

Si **no** se cumple la cadena del apartado 9.7.5 (por ejemplo método `NONE`, costo ausente o cero, o sin MARKUP/MARGIN), el SPA hace **`GET default-price`** típicamente con **`document_type_id`** (y parámetros que el backend sí interpreta, p. ej. **`brand_id`**) para rellenar **`unit_price`** y, si viene en la respuesta, **`purchase_unit_cost`**. Tras cambiar la **unidad** en pantalla puede seguir llamando a este endpoint incluyendo `unit` en la query por coherencia con otras llamadas, pero **el precio devuelto no se filtra aún por esa unidad en el servidor** (ver 9.7.3). Esto cubre: selección inicial de producto, cambio de **unidad** o **tipo de precio** cuando el precio **no** sale del bloque «costo + margen/markup».

#### 9.7.7 Coherencia de **cantidad**, **descuento** y totales de línea

- **Cantidad (`Qty`):** no debe cambiar el **precio unitario** por sí sola; solo el **importe de línea** y los totales del documento (**subtotal**, **descuento**, **total**), que el formulario agrega en base a **`final_price`** (o equivalente) por línea.
- **Porcentaje de descuento (`Disc %`):** recalcula el importe de línea manteniendo el precio unitario (salvo decisiones posteriores del usuario sobre el campo precio).
- **Importe de línea después de descuento (referencia frontend):** en esencia **`cantidad × unit_price × (1 − Disc%/100)`** (con el descuento acotado a 0–100 % donde la UI lo aplica).

#### 9.7.8 **Margin %** y modo manual

- Si **`pricing_rule`** (o la lógica asociada) indica precio **manual**, al editar solo **Margen %** no se debe sobreescribir el **precio unitario** automáticamente; igualmente se actualizan **totales de línea** donde corresponda.
- Si **no** es manual y el método del tipo de precio es markup/margen, al cambiar **Margen %** se puede volver a derivar **`unit_price`** desde **`_purchase_unit_cost`** y luego recalcular la línea.

#### 9.7.9 Aclaración: `ProductPrice` (`is_purchase` / `is_sale`) y método del tipo de precio

- **Si el `PriceType` usa `MARKUP` o `MARGIN`:** en documentos de venta, el **costo unitario de compra** que alimenta la fórmula proviene de filas **`appinventory_productprice`** con **`is_purchase=True`** (activas; el API `purchase-cost` prioriza la unidad de la línea cuando aplica). Sobre ese costo se aplica markup o margen para obtener el **precio de venta** de la línea.
- **Si el método es `NONE` (“list price only”):** no significa que el sistema “no use” precios de venta en `ProductPrice`. Significa que **no** se calcula el precio de venta con la fórmula desde el costo de compra. El precio de lista / catálogo sigue apoyándose en filas de **venta**, típicamente **`is_sale=True`** (p. ej. elección en `default-price`: predeterminado de venta y fallbacks), distinto del camino “costo `is_purchase` + fórmula”.

La guía en pantalla para administradores del tipo de precio está en **`vuefrontend/src/components/inventory/PriceTypePricingGuide.vue`**.

---

## 10. Billing (Stripe SaaS — `appbilling`)

Monetización SaaS con **Stripe Checkout**, **Customer Portal** y webhooks. La app Django vive en **`app/appbilling/`** (schema **public**, `SHARED_APPS`), al mismo nivel que `appinventory`, `apptransactions`, etc.

**Dominio producción:** `jobrhythm.net` · **API:** `https://api.jobrhythm.net` · **Webhook Stripe:** `https://api.jobrhythm.net/stripe/webhook/`

### 10.1 Arquitectura y schema

| Capa                                           | Ubicación                                                                        |
| ---------------------------------------------- | -------------------------------------------------------------------------------- |
| Modelos `Plan`, `Subscription`, `PaymentEvent` | Schema **public** (`appbilling`)                                                 |
| Campos trial en `tenants.Tenant`               | `trial_start`, `trial_end`, `on_trial`, `paid_until`                             |
| Datos operativos (crews, contratos, etc.)      | Schema por tenant                                                                |
| Stripe Customer                                | Se crea en la **primera visita a Billing** (checkout o portal), no en onboarding |

Las tablas en PostgreSQL conservan el prefijo histórico **`billing_*`** (`billing_plan`, `billing_subscription`, `billing_paymentevent`) mediante `db_table` en los modelos.

### 10.2 Modelos y planes

Planes sembrados con `seed_plans` (precios alineados con [getjobrhythm.com/pricing.html](https://getjobrhythm.com/pricing.html)):

| Slug           | Mensual | Anual (−15 %) | `max_crews` | `max_users`      |
| -------------- | ------- | ------------- | ----------- | ---------------- |
| `starter`      | $436    | $4,447        | 3           | 1                |
| `professional` | $877    | $8,945        | 10          | 10 (recomendado) |
| `enterprise`   | $1,758  | $17,931       | ilimitado   | ilimitado        |

El plan sugerido al upgrade viene de `landing_selected_plan` / `recommended_plan` del onboarding.

### 10.3 Endpoints API

| Método | Ruta                                           | Auth         | Descripción                                                   |
| ------ | ---------------------------------------------- | ------------ | ------------------------------------------------------------- |
| GET    | `/api/billing/status/`                         | JWT Bearer   | Estado trial/suscripción, plan sugerido                       |
| GET    | `/api/billing/public-plans/`                   | Público      | Catálogo activo (landing, sin auth)                           |
| GET    | `/api/billing/plans/`                          | JWT Bearer   | Mismo catálogo (app `/billing`)                               |
| POST   | `/api/billing/create-checkout-session/`        | JWT Bearer   | Body: `plan_slug`, `billing_interval` (`monthly` \| `yearly`) |
| POST   | `/api/billing/create-customer-portal-session/` | JWT Bearer   | URL portal Stripe                                             |
| POST   | `/stripe/webhook/`                             | Firma Stripe | Sincroniza suscripciones e invoices                           |

Los **price IDs** de Stripe solo se resuelven en backend (modelo `Plan`), nunca desde el frontend.

### 10.4 Trial, acceso workspace y límites de cuadrillas

**Fuente de verdad:** `tenants.services.access.get_tenant_access(tenant)` — orden: `is_active` → billing (`get_billing_access`).

| Condición                | `access_allowed` | `access_reason`                         | HTTP API | Pantalla SPA          |
| ------------------------ | ---------------- | --------------------------------------- | -------- | --------------------- |
| `is_active=false`        | false            | `tenant_inactive`                       | **403**  | `/account-suspended`  |
| Trial OK o Stripe OK     | true             | `trial` / `active` / …                  | —        | App normal            |
| Trial vencido / sin pago | false            | `trial_expired` / `no_subscription` / … | **402**  | `/billing?reason=...` |

- **Trial:** 30 días desde onboarding (`start_trial_for_tenant`). Requiere `on_trial=true` y `now < trial_end`.
- **Enforcement:** `tenants.middleware.TenantAccessEnforcementMiddleware` (schema tenant, no public):
  - `/api/*` → 403 o 402 (exentas: `/api/billing/…`, **`/api/auth/`**, …)
  - **`/admin/*`** → HTML 403 (bloquea login y todo el admin del tenant si trial venció o workspace inactivo)
- **Login:** `assert_login_allowed` — solo bloquea `tenant_inactive`; billing vencido permite JWT → guard manda a `/billing`.
- **Grace `past_due`:** 7 días (`BILLING_PAST_DUE_GRACE_DAYS`).
- **Cuadrillas:** `crewsapp` → `appbilling.services.crews.validate_crew_create`.
- **Frontend:** guard Vue (`tenant_active` primero), interceptor axios 403/402, rutas `/billing`, `/account-suspended`.

Admin **public** (`api.jobrhythm.net/admin`) no se ve afectado.

### 10.5 Variables de entorno Stripe

Definir **solo** en `envs/backend.env` del VPS (plantilla: `envs/backend.dev.example.env`). **No** pegar claves reales en markdown ni en Git.

| Variable                                   | Descripción                                                  |
| ------------------------------------------ | ------------------------------------------------------------ |
| `STRIPE_SECRET_KEY`                        | Clave secreta Stripe (Dashboard → Developers → API keys)     |
| `STRIPE_PUBLISHABLE_KEY`                   | Clave publicable (frontend / Checkout)                       |
| `STRIPE_WEBHOOK_SECRET`                    | Secreto del endpoint webhook (`whsec_…` en Stripe Dashboard) |
| `STRIPE_SUCCESS_URL`                       | URL post-checkout (opcional)                                 |
| `STRIPE_CANCEL_URL`                        | URL cancelación checkout                                     |
| `STRIPE_CUSTOMER_PORTAL_RETURN_URL`        | Return URL del portal de cliente                             |
| `BILLING_PAST_DUE_GRACE_DAYS`              | Días de gracia en `past_due` (default `7`)                   |
| `BILLING_ENFORCEMENT_ENABLED`              | Activar enforcement de billing                               |
| `STRIPE_*_PRODUCT_ID` / `STRIPE_*_PRICE_*` | IDs de productos/precios por plan (`seed_plans`)             |

```bash
# Ejemplo de nombres en envs/backend.env — valores reales solo en el servidor
STRIPE_SECRET_KEY=
STRIPE_PUBLISHABLE_KEY=
STRIPE_WEBHOOK_SECRET=
```

Correos transaccionales de trial: `DEFAULT_FROM_EMAIL=noreply@jobrhythm.net`.

### 10.6 Comandos de gestión

```bash
# Migraciones (schema public)
docker compose exec backend python manage.py migrate_schemas --shared

# Planes + Stripe IDs desde env
docker compose exec backend python manage.py seed_plans

# Trial dates en tenants existentes
docker compose exec backend python manage.py backfill_trial_dates

# Recordatorios trial (cron diario en VPS)
docker compose exec backend python manage.py send_trial_reminders
docker compose exec backend python manage.py send_trial_reminders --dry-run
```

**Admin Django (schema public):** ver [§10.8](#108-django-admin-solo-schema-public). Para el cliente legacy, ajustar manualmente `trial_end` y/o `Subscription`.

**Migración app `billing` → `appbilling` (solo si el VPS tenía la app antigua):**

```sql
UPDATE django_migrations SET app = 'appbilling' WHERE app = 'billing';
```

Luego `migrate_schemas --shared` para aplicar `appbilling.0002_rename_app_label_tables`.

### 10.7 Frontend y despliegue

| Archivo                                        | Rol                         |
| ---------------------------------------------- | --------------------------- |
| `vuefrontend/src/views/BillingPage.vue`        | UI planes, checkout, portal |
| `vuefrontend/src/views/BillingSuccessView.vue` | Retorno post-Stripe         |
| `vuefrontend/src/api/billing.js`               | Cliente API                 |
| `vuefrontend/src/router/index.js`              | Rutas + guard suscripción   |

Tras desplegar backend con cambios en `appbilling` o `tenants`: **`migrate_schemas --shared`**, **`seed_plans`**, configurar webhook en Stripe Dashboard apuntando a `https://api.jobrhythm.net/stripe/webhook/`.

**Precios en landing y app:** una sola fuente en el modelo `Plan` (admin o `seed_plans`). La landing (`pricing.html` / `pricing-en.html`) consume `GET /api/billing/public-plans/` vía `landing/src/js/pricing-plans.js` (mismo payload que `appbilling.catalog.list_active_plans`). En **getjobrhythm.com** la petición es **same-origin** (`/api/billing/public-plans/`) gracias al proxy en `nginx/default.conf` (bloque landing). En **local** (`npm start`, IP `192.168.x.x`) el script llama a `http://api.chalanpro.net:8000/api/billing/public-plans/` (requiere entrada en `hosts` y backend levantado). Tras cambiar precios en admin: `cd landing && npm run build` y desplegar `dist/`. En VPS también hace falta **pull** del backend (el endpoint devuelve 404 si el código no está desplegado).

### 10.8 Django admin: solo schema public

Las apps en **`SHARED_APPS`** (`tenants`, `appbilling`) registran modelos en el admin de Django. Sin restricción adicional, esos módulos también aparecen cuando un superusuario entra a `/admin/` desde el **subdominio de un cliente** (p. ej. `phoenix.jobrhythm.net`), lo cual no debe ocurrir.

**Solución compartida:** `PublicSchemaOnlyAdminMixin` en `app/project/admin_mixins.py`. Comprueba que `connection.schema_name` (o `request.tenant.schema_name`) sea el schema **public** antes de conceder permisos de módulo, vista, alta, edición o borrado.

| `ModelAdmin`        | App          | Modelos        |
| ------------------- | ------------ | -------------- |
| `TenantAdmin`       | `tenants`    | `Tenant`       |
| `DomainAdmin`       | `tenants`    | `Domain`       |
| `PlanAdmin`         | `appbilling` | `Plan`         |
| `SubscriptionAdmin` | `appbilling` | `Subscription` |
| `PaymentEventAdmin` | `appbilling` | `PaymentEvent` |

**Orden de herencia recomendado:** el mixin va **primero** (p. ej. `class TenantAdmin(PublicSchemaOnlyAdminMixin, TenantAdminMixin, admin.ModelAdmin)`).

**Dónde sí se ve todo (operador / dueño del SaaS):**

| Entorno              | URL típica                             |
| -------------------- | -------------------------------------- |
| Producción           | `https://api.jobrhythm.net/admin/`     |
| Local (ubuntu-house) | `http://api.chalanpro.net:8000/admin/` |

**Dónde no deben aparecer TENANTS ni BILLING (clientes):**

| Entorno        | URL típica                                                                       |
| -------------- | -------------------------------------------------------------------------------- |
| App del tenant | `https://{tenant}.jobrhythm.net` → `/admin/` (o `:8080/admin/` en dev con proxy) |

**Añadir un nuevo modelo solo-admin-public:** importar `PublicSchemaOnlyAdminMixin` desde `project.admin_mixins` y aplicarlo al `ModelAdmin` del modelo en `SHARED_APPS`.

---

## 12. Troubleshooting

### 10.1 El Frontend No Carga

1. Verificar que el build se completó:

   ```bash
   docker compose logs frontend
   ```

2. Verificar archivos en `./app/vuefrontend/dist/`:

   ```bash
   ls -la /opt/chalanpro/app/vuefrontend/dist/
   ```

3. Reconstruir el frontend:
   ```bash
   docker compose up -d --build frontend
   ```

### 10.2 El Backend No Responde

1. Verificar logs:

   ```bash
   docker compose logs backend
   ```

2. Verificar conexión a la base de datos:

   ```bash
   docker compose exec backend python manage.py check --database default
   ```

3. Ejecutar migraciones:
   ```bash
   docker compose exec backend python manage.py migrate_schemas
   ```

### 10.3 Problemas con Multi-Tenant

1. Verificar que el dominio esté en la base de datos:

   ```bash
   docker compose exec backend python manage.py shell
   >>> from tenants.models import Domain
   >>> Domain.objects.all()
   ```

2. Verificar que el dominio esté en ALLOWED_HOSTS (se actualiza dinámicamente cada 5 min)

3. Verificar logs del middleware:
   ```bash
   docker compose logs backend | grep -i "allowed_hosts\|csrf"
   ```

### 10.4 Certificados SSL No Se Generan

1. Verificar que los DNS estén configurados:

   ```bash
   nslookup chalanpro.net
   nslookup api.chalanpro.net
   ```

2. Verificar que el puerto 80 esté abierto:

   ```bash
   sudo ufw status
   ```

3. Verificar que Nginx esté corriendo:
   ```bash
   docker compose ps nginx
   ```

### 10.5 Errores 502 Bad Gateway

**Síntomas:**

- Errores 502 en el navegador al intentar acceder a `/api/` o `/media/`
- Nginx no puede conectar con el backend

**Diagnóstico:**

1. **Revisar logs de Nginx para errores de conexión:**

   ```bash
   docker compose logs --since "2025-12-21T00:00:00" nginx 2>&1 | grep -E "error|502|Connection refused" | tail -30
   ```

2. **Verificar estado del backend:**

   ```bash
   docker compose ps backend
   docker compose logs --tail=20 backend
   ```

3. **Verificar resolución DNS desde Nginx:**

   ```bash
   docker compose exec nginx getent hosts backend
   ```

4. **Verificar conectividad:**
   ```bash
   docker compose exec nginx ping -c 2 chalanpro_backend
   ```

**Soluciones:**

1. **Si el backend está caído:**

   ```bash
   docker compose restart backend
   docker compose logs -f backend
   ```

2. **Si hay problema de resolución DNS (IP cacheada):**
   - La configuración actual de Nginx ya incluye resolución DNS dinámica
   - Reiniciar Nginx para refrescar la caché:

   ```bash
   docker compose restart nginx
   ```

3. **Verificar que la configuración de Nginx tenga resolver DNS:**
   - Debe incluir `resolver 127.0.0.11 valid=10s;` en cada bloque `server`
   - Los `proxy_pass` deben usar variables: `set $backend_upstream http://backend:8000; proxy_pass $backend_upstream;`

**Nota:** Desde Diciembre 2024, la configuración de Nginx incluye resolución DNS dinámica para evitar este problema automáticamente.

### 10.6 Problemas con WebSocket

**Importante:** El servidor usa **Daphne (ASGI)** en lugar de Gunicorn (WSGI) para soportar conexiones WebSocket.

1. **Verificar que Daphne esté corriendo:**

   ```bash
   docker compose logs backend | grep -i "daphne\|listening"
   ```

   Deberías ver: `Listening on TCP address 0.0.0.0:8000`

2. **Verificar conexiones WebSocket en los logs:**

   ```bash
   docker compose logs -f backend | grep -i "websocket\|tenant"
   ```

   Deberías ver mensajes como: `✅ Tenant configurado para WebSocket: [schema_name]`

3. **Si WebSocket no conecta:**
   - Verificar que el servidor esté usando Daphne (no Gunicorn):
     ```bash
     docker compose exec backend ps aux | grep daphne
     ```
   - Verificar configuración de Nginx para `/ws/`:
     ```bash
     cat nginx/default.conf | grep -A 10 "location /ws/"
     ```
   - Verificar que el middleware de tenant esté funcionando:
     ```bash
     docker compose logs backend | grep "Tenant configurado"
     ```

4. **Reiniciar el backend si es necesario:**

   ```bash
   docker compose restart backend
   ```

5. **Verificar en el navegador:**
   - Abrir consola del navegador (F12)
   - Buscar mensajes de conexión WebSocket
   - Deberías ver: `🔌 Conectando WebSocket a: wss://[dominio]/ws/calendar-updates/`
   - Y luego: `Conexión WebSocket establecida.`

**Nota:** Las conexiones WebSocket requieren que el servidor use ASGI (Daphne). Si el servidor está usando Gunicorn, las conexiones WebSocket fallarán con errores 404.

---

## 13. Contacto y Soporte

Para problemas o preguntas:

- Revisar logs: `docker compose logs -f`
- Consultar esta documentación
- Contactar al equipo de desarrollo

---

**Última actualización:** Diciembre 2025  
**Versión del documento:** 1.0
