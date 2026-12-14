# Hallazgos de seguridad confirmados - ImageFlow

**Alcance:** revisión del código fuente entregado. Estos puntos son limitaciones reales del prototipo y no deben presentarse como controles ya resueltos.

## Hallazgo 1. Comunicación HTTP sin TLS

**Evidencia en el código:** los servicios y el cliente usan direcciones `http://` (FastAPI en el puerto 8000 y Go en el 8080). El servidor Go inicia con `ListenAndServe`, no con `ListenAndServeTLS`.

**Riesgo:** en una red no confiable, las credenciales del inicio de sesión y los JWT pueden ser observados o interceptados durante el tránsito.

**Estado:** aceptable solo para laboratorio local; pendiente para despliegue en red.

**Mejora:** publicar ambos servicios detrás de un proxy inverso con HTTPS/TLS, certificados válidos y redirección HTTP a HTTPS. No enviar credenciales ni tokens por HTTP en redes compartidas.

## Hallazgo 2. Persistencia de usuarios en archivo JSON

**Evidencia en el código:** `auth-service/app/store.py` lee y escribe el archivo indicado por `IMAGEFLOW_AUTH_DB`; la configuración de demostración lo establece como `app-go/data/users.json`. El archivo conserva `password_hash` y `role`; el hash usa Argon2id y no guarda la contraseña en claro.

**Riesgo:** el archivo local no ofrece transacciones, control concurrente distribuido, replicación ni administración centralizada de identidades. Una pérdida o alteración del archivo afecta las cuentas.

**Control existente:** las contraseñas no se guardan en texto plano; se almacenan como hashes Argon2id. El archivo se escribe con permisos restrictivos en sistemas compatibles.

**Estado:** adecuado para prototipo académico local; limitado para despliegue multiusuario/multiinstancia.

**Mejora:** migrar a una base de datos con controles de acceso, copias de seguridad, migraciones y gestión segura de credenciales.

## Hallazgo 3. JWT sin revocación inmediata

**Evidencia en el código:** FastAPI emite JWT con expiración de 30 minutos y Go valida firma, emisor y expiración. No existe lista de revocación, identificador de sesión consultado en servidor ni endpoint de cierre de sesión que invalide tokens.

**Riesgo:** si un token se pierde o se roba, seguirá siendo aceptado hasta su expiración, salvo que se rote el secreto compartido.

**Estado:** pendiente. La expiración limita la duración del riesgo, pero no equivale a revocación inmediata.

**Mejora:** implementar sesiones con identificador (`jti`) y almacenamiento de revocación, o usar tokens de acceso de corta duración junto con refresh tokens rotatorios y revocables.

## Control por roles incorporado en la versión corregida

La ruta `DELETE /api/v1/images/{id}` exige un JWT válido con rol `admin`. Un usuario con rol `user` recibe HTTP 403. Las pruebas Go incluyen esta denegación y el flujo administrativo permitido. La carga, consulta y descarga siguen disponibles para cualquier usuario autenticado.

## Conclusión para la defensa

Los tres hallazgos principales que se pueden confirmar son: **HTTP sin TLS**, **usuarios persistidos en JSON** y **ausencia de revocación inmediata de JWT**. Son limitaciones reconocidas del prototipo. La autenticación y la protección Argon2id siguen funcionando; no se debe confundir el uso de JSON con almacenamiento de contraseñas en texto plano.
