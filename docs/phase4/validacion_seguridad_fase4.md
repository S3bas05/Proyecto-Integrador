# ImageFlow - Fase 4: Validación final de seguridad

**Proyecto:** ImageFlow, Proyecto Integrador de tercer nivel  
**Modalidad:** Individual  
**Alcance:** Fundamentos de Seguridad aplicados al proyecto de tercer nivel. No se incluyen entregables de cuarto nivel ni validaciones de infraestructura de redes.

## 1. Objetivo y alcance de validación

Comprobar mediante pruebas reproducibles que los controles de seguridad implementados en ImageFlow responden de forma esperada ante credenciales válidas e inválidas, solicitudes autenticadas y no autenticadas, roles con y sin permiso, tokens alterados o expirados, intentos repetidos de inicio de sesión y archivos no permitidos o superiores al tamaño máximo.

La validación se ejecutó el 13 de diciembre de 2026 en entorno local. FastAPI se ejecutó en `127.0.0.1:18000` y el servidor Go en `127.0.0.1:18080`. Las contraseñas y el secreto JWT se generaron localmente y no forman parte de la evidencia ni del repositorio.

## 2. Validación de autenticación y autorización

### 2.1 Autenticación

- **Acceso válido:** FastAPI recibió las credenciales de la cuenta de demostración y respondió HTTP 200 con un token Bearer JWT y una vigencia de 1800 segundos.
- **Credenciales inválidas:** FastAPI respondió HTTP 401 y no emitió un token.
- **Protección de credenciales:** el archivo `users.json` almacenó un hash con prefijo `$argon2id$`; no se encontró la contraseña en texto plano.
- **Sesión inválida:** el servidor Go rechazó tokens manipulados o expirados con HTTP 401.
- **Protección ante intentos repetidos:** después de cinco intentos fallidos dentro de la ventana configurada, el sexto intento recibió HTTP 429.

### 2.2 Autorización

- **Acceso permitido:** el token con rol `admin` pudo consultar `/api/v1/admin/security-status` y recibió HTTP 200.
- **Acceso restringido:** el token válido con rol `user` fue reconocido, pero recibió HTTP 403 al solicitar el mismo recurso administrativo.
- **Diferencia entre 401 y 403:** HTTP 401 representa ausencia de una autenticación válida; HTTP 403 representa una identidad autenticada que no tiene el rol requerido para el recurso.

**Política de autorización aplicada:** la ruta administrativa y la eliminación de imágenes exigen el rol `admin`. Un usuario con rol `user` puede cargar, consultar y descargar, pero recibe HTTP 403 al intentar eliminar. El aislamiento de imágenes por propietario sigue pendiente.

## 3. Controles evaluados

| Control | Implementación comprobada | Estado |
|---|---|---|
| Autenticación centralizada | FastAPI valida credenciales y emite JWT. | Funciona |
| Protección de contraseñas | Argon2id mediante `argon2-cffi`; no es cifrado reversible. | Funciona |
| Validación de JWT | Go verifica algoritmo HS256, firma HMAC, emisor, sujeto, expiración y rol permitido. | Funciona |
| Autorización por roles | La ruta administrativa y la eliminación requieren rol `admin`; usuario autenticado puede cargar, consultar y descargar. | Funciona según la política implementada |
| Limitación de intentos | Cinco fallos por IP dentro de 60 segundos; siguiente intento bloqueado temporalmente. | Funciona en el proceso probado |
| Validación de carga | Detección del tipo real, lista de formatos permitidos y límite de 10 MiB. | Funciona en las pruebas realizadas |
| Protección de transporte | No hay HTTPS/TLS en el entorno local. | Pendiente |
| Auditoría persistente | No se guardan eventos inmutables de las operaciones críticas. | Pendiente |

## 4. Pruebas finales y resultados

Las pruebas P1-P11 se ejecutaron contra los servicios locales; P12-P13 se verificaron mediante pruebas automatizadas Go con servidor HTTP de prueba (`httptest`). En todos los casos se comparó el resultado obtenido con el comportamiento esperado.

| ID | Prueba | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|
| P1 | Inicio de sesión con credenciales válidas | HTTP 200 y JWT Bearer | HTTP 200; token emitido | Aprobada |
| P2 | Inicio de sesión con contraseña incorrecta | HTTP 401 | HTTP 401; acceso rechazado | Aprobada |
| P3 | Revisar hash de contraseña en `users.json` | Prefijo `$argon2id$`; sin contraseña en claro | Hash Argon2id; contraseña ausente | Aprobada |
| P4 | Consultar imágenes sin token | HTTP 401 | HTTP 401 | Aprobada |
| P5 | Usuario `user` solicita ruta administrativa | HTTP 403 | HTTP 403 | Aprobada |
| P6 | Usuario `admin` solicita ruta administrativa | HTTP 200 | HTTP 200 | Aprobada |
| P7 | Solicitud con token manipulado | HTTP 401 | HTTP 401 | Aprobada |
| P8 | Solicitud con token expirado | HTTP 401 | HTTP 401 | Aprobada |
| P9 | Seis intentos fallidos consecutivos | Cinco respuestas 401 y luego HTTP 429 | `[401, 401, 401, 401, 401, 429]` | Aprobada |
| P10 | Carga de archivo de texto no permitido | HTTP 415 | HTTP 415 | Aprobada |
| P11 | Carga de archivo superior a 10 MiB | HTTP 413 | HTTP 413 | Aprobada |
| P12 | Usuario `user` intenta eliminar una imagen | HTTP 403 | HTTP 403 tras aplicar control de rol | Aprobada en pruebas automatizadas |
| P13 | Usuario `admin` elimina una imagen | HTTP 200 | HTTP 200 en flujo de integración | Aprobada en pruebas automatizadas |

Además, se ejecutaron las pruebas automatizadas de FastAPI: **6 aprobadas**. En Go se ejecutaron `go test ./...`, `go test -race ./...` y `go vet ./...`; los paquetes con pruebas finalizaron correctamente, la prueba con detector de condiciones de carrera no reportó fallos y `go vet` no emitió observaciones.

La evidencia textual de ejecución se conserva en `evidence/pruebas_seguridad_fase4.txt`. Las pruebas automatizadas complementan las trece verificaciones de integración y autorización documentadas; no sustituyen las capturas de pantalla que deban tomarse durante la demostración académica.

## 5. Trazabilidad final

| Proyecto | Riesgo | Requisito | Control | Prueba | Resultado |
|---|---|---|---|---|---|
| ImageFlow - tercer nivel | R-01 Compromiso de credenciales | RF-SEC-01, RF-SEC-03, RF-SEC-08 | Login FastAPI, Argon2id y JWT con expiración y firma | P1, P2, P3, P7, P8 | Aprobadas |
| ImageFlow - tercer nivel | R-02 Acceso no autorizado a operaciones | RF-SEC-02, RF-SEC-06 | Middleware JWT y rol `admin` para ruta administrativa y eliminación | P4, P5, P6, P12, P13 | Aprobada para las rutas y operaciones verificadas |
| ImageFlow - tercer nivel | R-03 Carga insegura de archivos | RF-SEC-05, RF-SEC-07 | Detección MIME, lista permitida y límite de 10 MiB | P10, P11 y pruebas unitarias Go de carga | Aprobadas para tipo y tamaño probados |
| ImageFlow - tercer nivel | R-04 Intercepción de comunicaciones | RF-SEC-04, RF-SEC-08 | JWT firmado y validación de sesión | P7, P8 | Parcial: la integridad/validez del token se comprueba; TLS no está habilitado y queda pendiente |
| ImageFlow - tercer nivel | R-05 Alteración de metadatos o logs | RF-SEC-02, RF-SEC-06 | Persistencia JSON y control de acceso general | P5, P6 y pruebas de persistencia Go | Parcial: hay persistencia de metadatos, pero no auditoría inmutable ni registro de usuario/acción/resultado |
| ImageFlow - tercer nivel | R-06 Agotamiento de recursos | RF-SEC-05, RF-SEC-07 | Límite de tamaño y rate limit de login | P9, P11 | Aprobadas en el proceso local; el rate limit no es distribuido |

## 6. Hallazgos y recomendaciones

### 6.1 Controles que funcionan

1. FastAPI rechaza credenciales inválidas y entrega tokens únicamente después de validar credenciales.
2. Las contraseñas se guardan como hashes Argon2id.
3. Go rechaza tokens ausentes, manipulados y expirados.
4. La ruta administrativa diferencia al rol `admin` del rol `user`.
5. La carga rechaza formatos no permitidos y archivos por encima de 10 MiB.
6. El servicio limita intentos fallidos de autenticación.

### 6.2 Debilidades encontradas y riesgos pendientes

1. **Transporte sin cifrar:** las pruebas locales utilizan HTTP. En una red no confiable, credenciales o tokens podrían quedar expuestos durante el tránsito.
2. **Usuarios almacenados en JSON:** `users.json` conserva hashes Argon2id y roles, pero no ofrece transacciones, replicación ni gestión centralizada de identidades. Las contraseñas no se almacenan en texto plano.
3. **Sin auditoría persistente:** no se conserva un registro protegido de usuario, fecha, acción y resultado para carga, descarga, eliminación y accesos denegados.
4. **Rate limit en memoria:** el contador se pierde al reiniciar FastAPI y no se comparte entre varias instancias.
5. **Sin revocación inmediata de tokens:** un JWT emitido continúa siendo válido hasta su expiración, salvo que el secreto se rote.
6. **Almacenamiento de metadatos local:** `metadata.json` no ofrece transacciones distribuidas ni alta disponibilidad.
7. **Sin aislamiento por propietario:** todos los usuarios autenticados comparten el catálogo de imágenes.

### 6.3 Recomendaciones

- Habilitar HTTPS/TLS mediante un proxy inverso o terminación TLS administrada y evitar enviar credenciales o JWT por HTTP fuera del laboratorio.
- Incorporar auditoría append-only con usuario, fecha/hora UTC, acción, recurso y resultado; restringir su modificación y proteger su almacenamiento.
- Mover el rate limit a un almacenamiento compartido si se despliega más de una instancia.
- Implementar revocación o sesiones con identificador y rotación segura de tokens si se requiere cierre de sesión inmediato.
- Migrar las cuentas y metadatos a una base de datos transaccional cuando el despliegue requiera varias instancias o administración centralizada; establecer copias de seguridad.
- Mantener pruebas de regresión para la política de roles: user puede cargar/consultar/descargar; solo admin puede eliminar y acceder a la ruta administrativa. Añadir pruebas de carga controlada antes de producción.

## 7. Conclusiones

La validación confirma que los controles implementados de autenticación, protección de contraseñas, validación de JWT, límite de intentos y validación básica de archivos responden como se esperaba en el entorno local. Las pruebas diferencian autenticación (200/401) de autorización (200/403) y superan el mínimo de cinco pruebas exigido para el proyecto de tercer nivel.

El cifrado de comunicaciones, la revocación inmediata de JWT y la auditoría persistente no deben declararse como completamente implementados. Se registran como hallazgos pendientes y se proponen acciones concretas para reducir los riesgos identificados. El alcance de este documento corresponde únicamente a ImageFlow de tercer nivel.

## 8. Firma

**Estudiante responsable:** ____________________________________  
**Firma:** ____________________________________  
**Fecha:** 13 de diciembre de 2026
