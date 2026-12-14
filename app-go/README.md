# ImageFlow - Aplicación Go

Cliente y servidor de negocio desarrollados en Go. La autenticación se realiza mediante el servicio FastAPI ubicado en `../auth-service`; por ello, las rutas `/api/v1/*` exigen un JWT Bearer válido.

## Requisitos

- Go 1.22 o superior.
- Python 3.10 o superior para el servicio FastAPI.
- Dependencias de `../auth-service/requirements.txt`.

## Ejecución recomendada

Ejecuta desde la raíz del repositorio, no desde esta carpeta:

```bash
./scripts/setup_demo.sh
./scripts/run_auth.sh
./scripts/run_server.sh
./scripts/run_client.sh
```

El cliente solicita usuario y contraseña, se autentica con FastAPI (`http://localhost:8000/auth/token`), recibe un JWT y lo adjunta en el encabezado `Authorization: Bearer` en cada operación de imágenes.

## Configuración directa

El servidor Go requiere `IMAGEFLOW_JWT_SECRET`, con el mismo secreto de al menos 32 bytes configurado en FastAPI. También admite `IMAGEFLOW_HOST`, `IMAGEFLOW_PORT` e `IMAGEFLOW_DATA_DIR`. El cliente admite `IMAGEFLOW_SERVER_URL` e `IMAGEFLOW_AUTH_URL`.

## Endpoints Go

- `GET /health`: público.
- `POST /api/v1/images`: requiere autenticación (rol `user` o `admin`).
- `GET /api/v1/images`: requiere autenticación (rol `user` o `admin`).
- `GET /api/v1/images/{id}/download`: requiere autenticación (rol `user` o `admin`).
- `DELETE /api/v1/images/{id}`: requiere autenticación y rol `admin`.
- `GET /api/v1/admin/security-status`: requiere rol `admin`.

## Pruebas

La evidencia final de seguridad del proyecto de tercer nivel está documentada en `../docs/phase4/validacion_seguridad_fase4.md`.

```bash
go test ./...
go test -race ./...
go vet ./...
```

Las pruebas de transporte incluyen el rechazo de solicitudes sin token, la denegación del rol `user` en rutas administrativas y al eliminar imágenes, y el acceso permitido del rol `admin`.

## Nota de seguridad

La aplicación es un prototipo académico para ejecución local. Para producción se requiere HTTPS, rotación y gestión segura de secretos, persistencia robusta de usuarios, rate limiting distribuido, auditoría, recuperación de cuentas y controles operativos adicionales.
