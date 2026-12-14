# ImageFlow Auth Service

Servicio FastAPI de autenticación para ImageFlow.

## Endpoints

- `GET /health`: disponibilidad pública.
- `POST /auth/token`: recibe `username` y `password` como formulario OAuth2 y devuelve JWT Bearer.
- `GET /auth/me`: devuelve usuario y rol del token.

## Seguridad

- Hash de contraseñas Argon2id mediante `argon2-cffi`.
- JWT HS256 con emisor `imageflow-auth` y vencimiento a los 30 minutos.
- Secreto compartido con Go por `IMAGEFLOW_JWT_SECRET` (mínimo 32 bytes).
- Máximo 5 intentos fallidos por IP en 60 segundos. La ventana se mantiene en memoria del proceso.
- No existe registro público. Las cuentas iniciales se generan localmente mediante `scripts/setup_demo.sh`; las contraseñas se entregan una sola vez y no se escriben en `.env`.
- `users.json` guarda hashes Argon2id y roles, nunca contraseñas en claro. Es persistencia local basada en JSON, no una base de datos transaccional.
- No existe revocación inmediata ni lista de bloqueo de JWT; el token permanece aceptado hasta su expiración (30 minutos), salvo rotación del secreto.

Ejecutar desde la raíz del repositorio: `./scripts/run_auth.sh`.
