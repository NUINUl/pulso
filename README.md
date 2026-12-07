# Pulso

Monitor de caídas con planes Free y Pro. Revisa tus sitios, guarda la latencia y avisa cuando caen y cuando se recuperan.

> En construcción: proyecto 1 (núcleo).

## Correr en local

Requisitos: Docker y Docker Compose.

```bash
cp .env.example .env        # y cambia las claves
docker compose up -d --build
curl http://localhost:8000/health
```

## Estructura

| Ruta | Contenido |
| --- | --- |
| `app/core/` | Configuración, conexión a la base, modelos y límites por plan |
| `app/api/` | API (FastAPI) |
| `app/migrations/` | Migraciones de Alembic |
| `compose.yaml` | Servicios para correr todo junto |
