# Guía breve para defender la seguridad de ImageFlow

## Recorrido que debes explicar

1. `app-go/cmd/client/main.go`: el cliente pide usuario y contraseña, llama a `client.Authenticate()` y conserva el JWT con `api.SetToken(token)`.
2. `app-go/internal/client/auth.go`: construye un formulario `application/x-www-form-urlencoded`, hace POST a FastAPI `/auth/token` y extrae `access_token`.
3. `auth-service/app/main.py`: busca el usuario, verifica la contraseña, limita intentos fallidos y genera la respuesta JWT.
4. `auth-service/app/security.py`: crea el hash Argon2id y firma JWT HS256 con `iss`, `iat` y `exp`.
5. `auth-service/app/store.py`: lee y guarda usuarios en JSON; solo persiste `password_hash` y `role`.
6. `app-go/internal/client/api.go`: agrega `Authorization: Bearer <token>` a las operaciones protegidas.
7. `app-go/internal/security/auth.go`: verifica algoritmo, firma HMAC, emisor, expiración y rol del token.
8. `app-go/internal/transport/server.go`: aplica middleware a `/api/v1/*` y reserva la ruta administrativa para `admin`.

## Preguntas que puede hacer el docente

**¿Por qué Argon2id y no guardar la contraseña cifrada?**  
Porque el sistema solo necesita comprobar la contraseña. Un hash con salt no se revierte para recuperar el texto original. El cifrado reversible no es apropiado para almacenar contraseñas.

**¿Qué diferencia hay entre autenticación y autorización?**  
Autenticación verifica quién es el usuario. Autorización comprueba qué permisos tiene. Por eso un usuario puede iniciar sesión correctamente y aun así recibir HTTP 403 al intentar acceder a una ruta de administrador.

**¿Qué es un JWT?**  
Es un token firmado que contiene claims como usuario, rol, emisor y expiración. El cliente lo envía como Bearer y Go verifica que no haya sido alterado y que siga vigente.

**¿Por qué el secreto debe ser igual en FastAPI y Go?**  
FastAPI firma el token y Go verifica esa firma. Si los secretos son distintos, la verificación falla y el servidor responde HTTP 401.

**¿Qué significa HTTP 401 y HTTP 403?**  
401 significa que falta una autenticación válida. 403 significa que la identidad se reconoció, pero no tiene permiso para ese recurso.

**¿Qué ocurre si el token expira?**  
Go lo rechaza con HTTP 401. El usuario debe volver a iniciar sesión para obtener otro token.

**¿Qué control evita intentos repetitivos?**  
FastAPI permite cinco fallos por IP dentro de 60 segundos. El siguiente intento responde HTTP 429.

## Demostración recomendada

- Inicia FastAPI y Go en terminales separadas.
- Inicia sesión con la cuenta `demo` desde el cliente Go y consulta imágenes.
- Escribe una contraseña incorrecta y muestra que FastAPI responde 401.
- Prueba una solicitud a `/api/v1/images` sin encabezado Authorization y muestra 401.
- Con el token `demo`, consulta `/api/v1/admin/security-status` y muestra 403.
- Inicia sesión como `admin` y repite la ruta; debe responder 200.
- Muestra `app-go/data/users.json`: los valores empiezan por `$argon2id$`; no muestres contraseñas en la exposición.

## No afirmes

- Que se utiliza una base de datos relacional: la persistencia de usuarios y metadatos es local en JSON.
- Que el sistema ya utiliza HTTPS: la prueba local usa HTTP; HTTPS es pendiente para despliegue.
- Que el rate limit es distribuido: el contador vive en memoria del proceso FastAPI.
- Que los usuarios tienen aislamiento por propietario de imagen: la autorización actual se basa en roles y cualquier usuario autenticado puede operar sobre las imágenes del prototipo.
