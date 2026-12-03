# Taller Aruca — despliegue

Sistema de recepción y reparación de equipos. **React (Vite) + Flask (Python 3.12)** en un único contenedor (gunicorn sirve API y frontend).

| Entorno | Puerto | Contenedor | Rama |
| --- | --- | --- | --- |
| Producción | `3004` | `taller-aruca-prod` | `main` |
| Staging | `3005` | `taller-aruca-staging` | `staging` |

## Base de datos

Postgres local, base **`taller_aruca`** en el contenedor `aruca-postgres`:

- 10 tablas con PKs, FKs, unique e índices derivados de los modelos SQLAlchemy.
- Datos replicados: 3.315 notificaciones, 909 historial, 432 equipos, 402 órdenes, 229 clientes, 37 fotos, 8 usuarios, 2 pagos semanales.

## Variables

- Prod: `/srv/aruca/taller-prod/env/.env`
- Staging: `/srv/aruca/taller-staging/env/.env`

## Despliegue automático (CI/CD)

El workflow `.github/workflows/deploy.yml` corre en un **runner self-hosted** en este servidor (`aruca-server`, servicio systemd `actions.runner.Danniely8a-taller-aruca.aruca-server`):

- **push a `staging`** → despliega staging (`:3005`) automáticamente.
- **merge a `main`** → despliega producción (`:3004`) automáticamente.

> Flujo recomendado: trabajar en `staging`, push, probar, y pasar a `main` por PR. El deploy se hace solo.

### Runner self-hosted

```bash
# estado del runner
systemctl status actions.runner.Danniely8a-taller-aruca.aruca-server

# logs en vivo
journalctl -u actions.runner.Danniely8a-taller-aruca.aruca-server -f

# reiniciar
systemctl restart actions.runner.Danniely8a-taller-aruca.aruca-server
```

Instalado en `/opt/actions-runner`. Si se reinicia el servidor, arranca solo (systemd).

## Comandos (deploy manual, solo si hiciera falta)

```bash
cd /srv/aruca/taller-prod && docker compose --env-file env/.env up -d --build
cd /srv/aruca/taller-staging && docker compose --env-file env/.env up -d --build

# Base de datos
docker exec -it aruca-postgres psql -U aruca -d taller_aruca
```

## Nota sobre Vercel

El proyecto ya **no** se despliega en Vercel (se usa Docker + runner self-hosted). Se eliminó `vercel.json`. La integración de GitHub con Vercel quedó desactualizada y marca `Vercel: failure` (cuenta bloqueada) en cada commit, pero **no bloquea nada** (no es un check requerido en `main`).

Para eliminarlo por completo: GitHub → **Settings → Applications → Vercel → Configure → Uninstall**, o en Vercel → **Integrations → Git → Disconnect**.
