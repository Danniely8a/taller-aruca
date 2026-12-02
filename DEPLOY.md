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

## Comandos

```bash
cd /srv/aruca/taller-prod && docker compose --env-file env/.env up -d --build
cd /srv/aruca/taller-staging && docker compose --env-file env/.env up -d --build

# Base de datos
docker exec -it aruca-postgres psql -U aruca -d taller_aruca
```
