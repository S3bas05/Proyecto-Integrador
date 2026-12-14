# Guía de capturas de evidencia - ImageFlow Fase 4

Tomar capturas reales en el equipo donde se realizará la exposición. No incluir contraseñas, el valor de `IMAGEFLOW_JWT_SECRET`, tokens completos ni datos personales.

1. `01_login_valido_200.png`: solicitud a `POST /auth/token` con cuenta demo; mostrar HTTP 200 y ocultar el valor del token si aparece.
2. `02_login_invalido_401.png`: contraseña incorrecta; mostrar HTTP 401.
3. `03_hash_argon2id.png`: mostrar `app-go/data/users.json` con prefijo `$argon2id$`; ocultar o recortar cualquier otro dato que no sea necesario.
4. `04_recurso_sin_token_401.png`: `GET /api/v1/images` sin encabezado Authorization; mostrar HTTP 401.
5. `05_usuario_sin_permiso_403.png`: token de demo (no mostrar el token) en `/api/v1/admin/security-status`; mostrar HTTP 403.
6. `06_admin_autorizado_200.png`: cuenta admin accediendo a la misma ruta; mostrar HTTP 200.
7. `07_token_alterado_o_expirado_401.png`: prueba automatizada o solicitud con token manipulado/expirado; mostrar HTTP 401 sin exponer el token.
8. `08_rate_limit_429.png`: cinco fallos de autenticación seguidos por HTTP 429.
9. `09_formato_no_permitido_415.png`: carga de archivo de texto; mostrar HTTP 415.
10. `10_archivo_superior_limite_413.png`: carga controlada de archivo superior a 10 MiB; mostrar HTTP 413.
11. `11_pruebas_automatizadas.png`: terminal mostrando `6 passed` en pytest y `go test ./...` finalizado correctamente.
12. `12_codigo_middleware_roles.png`: editor mostrando `app-go/internal/security/auth.go` y `app-go/internal/transport/server.go`.
13. `13_usuario_no_puede_eliminar_403.png`: token de rol `user` intentando `DELETE /api/v1/images/{id}`; mostrar HTTP 403.
14. `14_admin_puede_eliminar_200.png`: token de rol `admin` eliminando una imagen de prueba; mostrar HTTP 200.

Para las capturas 13 y 14 usa una imagen de prueba desechable: el usuario `demo` debe recibir 403 al intentar borrarla y `admin` debe recibir 200. No reutilices una imagen importante. Los tokens deben permanecer ocultos en la terminal o en la herramienta HTTP.

En macOS: `Command + Shift + 4` permite seleccionar el área de pantalla. Guarda las capturas en una carpeta `evidence/screenshots/` dentro del proyecto. No inventes capturas: deben mostrar la ejecución real.
