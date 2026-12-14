# ImageFlow

**Plataforma empresarial para la gestión segura de imágenes**  
Proyecto Integrador - Entrega final de tercer nivel  
Asignatura: Programación Orientada a Objetos

ImageFlow es una aplicación cliente-servidor para cargar, registrar, consultar, buscar, descargar y eliminar imágenes. El cliente y servidor de negocio están desarrollados en Go y el servicio de autenticación está desarrollado en FastAPI.

## Alcance de la versión final

Esta versión integra el prototipo Go con un servicio FastAPI de autenticación. FastAPI verifica credenciales, almacena únicamente hashes Argon2id y emite tokens JWT con expiración de 30 minutos. El servidor Go valida la firma, el emisor y la expiración del token antes de permitir operaciones de imágenes.

El proyecto se desarrolla de forma individual. El alcance documentado corresponde al proyecto de tercer nivel y no incluye entregables de cuarto nivel.

## Seguridad implementada

- Contraseñas protegidas con Argon2id (hash no reversible).
- Inicio de sesión mediante `POST /auth/token` y rechazo de credenciales inválidas.
- Tokens JWT firmados con HS256, emisor validado y expiración de 30 minutos.
- Middleware de autenticación en Go para proteger `/api/v1/*`.
- Autorización por roles: `user` y `admin`; el endpoint administrativo exige `admin`.
- Limitación de intentos fallidos: 5 por IP en una ventana de 60 segundos (memoria del proceso).
- Las operaciones de imágenes requieren token Bearer válido.
- El endpoint `/health` permanece público para comprobar disponibilidad.

## Funcionalidades implementadas

- Cargar imágenes desde el cliente al servidor.
- Validar formato de imagen y tamaño máximo de 10 MiB.
- Registrar ID, nombre, tipo MIME, tamaño, categoría y fecha.
- Guardar los archivos binarios por separado de los metadatos JSON.
- Consultar todas las imágenes.
- Buscar por nombre y/o categoría.
- Descargar una imagen por su identificador.
- Eliminar una imagen y su registro.
- Informar errores de conexión, datos inválidos, formatos no permitidos, archivos demasiado grandes y recursos inexistentes.
- Autenticar usuarios con FastAPI y proteger las operaciones Go con JWT.

## Documentación de esta entrega

- Informe de seguridad Fase 3 PDF: `docs/phase3/Informe_ImageFlow_Fase3_Seguridad.pdf`.
- Informe de seguridad Fase 3 editable: `docs/phase3/Informe_ImageFlow_Fase3_Seguridad.docx`.
- Guía de defensa de seguridad: `docs/phase3/defensa_seguridad.md`.
- Informe técnico de Fase 2: `docs/phase2/Informe_Tecnico_ImageFlow_Fase2.pdf` y `.docx`.
- Diagrama: `docs/phase2/arquitectura_componentes.png`.
- Guion del video: `docs/phase2/guion_video.md`.
- Requisitos y trazabilidad de programación: `docs/requirements/` y `docs/traceability/`.
- Validación final de seguridad Fase 4 (tercer nivel): `docs/phase4/validacion_seguridad_fase4.md`.
- Evidencia reproducible de las pruebas: `evidence/pruebas_seguridad_fase4.txt`.
- Guía para capturas de pantalla: `evidence/guia_capturas_fase4.md`.

## Requisitos

- Go 1.22 o superior.
- Python 3.10 o superior.
- Dependencias Python de `auth-service/requirements.txt`.
- Git, si se desea clonar el repositorio.
- No se requieren dependencias externas de Go.

## Ejecutar ImageFlow con autenticación

Desde la raíz del repositorio, en macOS/Linux:

1. Crear un entorno virtual e instalar las dependencias:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r auth-service/requirements.txt
```

2. Crear configuración local (genera un secreto aleatorio y usuarios de demostración):

```bash
./scripts/setup_demo.sh
```

3. Abrir tres terminales en la raíz del proyecto:

```bash
./scripts/run_auth.sh
```

```bash
./scripts/run_server.sh
```

```bash
./scripts/run_client.sh
```

El cliente solicita usuario y contraseña. La contraseña no se muestra en terminales macOS/Linux compatibles. El script genera contraseñas aleatorias para `demo` y `admin`, las muestra una sola vez y crea en `users.json` únicamente sus hashes Argon2id. Guarda esas claves para la demostración; no quedan escritas en `.env`.

**Importante:** `.env` contiene el secreto JWT y credenciales locales. No debe subirse a Git. El secreto debe tener al menos 32 bytes y ser idéntico para FastAPI y Go.

## Pruebas automatizadas

La validación final ejecutada el 13 de diciembre de 2026 obtuvo 6 pruebas FastAPI aprobadas; las pruebas Go, Go race y go vet finalizaron sin observaciones. Los resultados están en `evidence/`. La matriz de 11 pruebas de integración y su trazabilidad se encuentra en `docs/phase4/validacion_seguridad_fase4.md`.

Desde la raíz:

```bash
source .venv/bin/activate
cd auth-service && python3 -m pytest -q
cd ../app-go && go test ./... && go vet ./...
```

Las pruebas de seguridad verifican autenticación correcta e incorrecta, almacenamiento Argon2id, token ausente, autorización por rol, limitación de intentos, token expirado y token manipulado.

## Estructura

```text
imageflow/
├── auth-service/
│   ├── app/
│   ├── tests/
│   └── requirements.txt
├── app-go/
│   ├── cmd/
│   │   ├── client/main.go
│   │   └── server/main.go
│   ├── internal/
│   │   ├── client/api.go
│   │   ├── handlers/image_handler.go
│   │   ├── models/image.go
│   │   ├── services/image_service.go
│   │   ├── storage/local.go
│   │   └── transport/server.go
│   ├── data/
│   ├── testdata/
│   ├── go.mod
│   └── README.md
├── docs/
│   ├── phase4/
│   ├── phase3/
│   ├── phase2/
│   ├── requirements/
│   ├── traceability/
│   └── use-cases/
├── LICENSE
├── .env.example
└── README.md
```

## Configuración

| Variable | Valor predeterminado | Uso |
|---|---|---|
| `IMAGEFLOW_HOST` | `0.0.0.0` | Interfaz donde escucha el servidor. |
| `IMAGEFLOW_PORT` | `8080` | Puerto HTTP. |
| `IMAGEFLOW_DATA_DIR` | `./data` | Carpeta donde se guardan imágenes y metadatos. |
| `IMAGEFLOW_SERVER_URL` | `http://localhost:8080` | URL a la que se conecta el cliente. |
| `IMAGEFLOW_AUTH_URL` | `http://localhost:8000` | URL del servicio FastAPI. |
| `IMAGEFLOW_JWT_SECRET` | Obligatoria | Secreto compartido de al menos 32 bytes para firmar/verificar JWT. |
| `IMAGEFLOW_AUTH_DB` | `./app-go/data/users.json` | Archivo local que almacena hashes y roles. |
| Cuentas iniciales | Generadas por `scripts/setup_demo.sh` | Usuarios `demo` y `admin`; las contraseñas se muestran una sola vez y solo se almacenan como hash. |

Para cambiar el puerto del servidor en macOS/Linux:

```bash
IMAGEFLOW_PORT=8081 go run ./cmd/server
```

En la terminal del cliente:

```bash
IMAGEFLOW_SERVER_URL=http://localhost:8081 go run ./cmd/client
```

Para utilizar otro equipo como servidor, reemplazar `localhost` por la IP del equipo servidor y permitir el puerto en el firewall. Esta configuración permite una prueba de laboratorio en la red local.

## Endpoints HTTP

| Método | Ruta | Función |
|---|---|---|
| GET | `http://localhost:8000/health` | Comprueba FastAPI. |
| POST | `/auth/token` (FastAPI) | Verifica credenciales y emite JWT. |
| GET | `/auth/me` (FastAPI) | Devuelve identidad y rol del token. |
| GET | `/api/v1/admin/security-status` (Go) | Ruta de demostración restringida a rol `admin`. |

Las rutas `/api/v1/images` requieren `Authorization: Bearer <token>`.


| Método | Ruta | Función |
|---|---|---|
| GET | `/health` | Comprueba la disponibilidad del servidor. |
| POST | `/api/v1/images` | Carga una imagen mediante `multipart/form-data`; campos `file` y `category`; requiere JWT. |
| GET | `/api/v1/images` | Consulta imágenes; admite filtros `name` y `category`; requiere JWT. |
| GET | `/api/v1/images/{id}/download` | Descarga una imagen por ID; requiere JWT. |
| DELETE | `/api/v1/images/{id}` | Elimina una imagen por ID; requiere JWT. |

## Almacenamiento y decisiones técnicas

- Archivos binarios: `app-go/data/images/`.
- Metadatos: `app-go/data/metadata.json`.
- Formatos aceptados: JPEG, PNG, GIF y WEBP.
- Tamaño máximo: 10 MiB (10 × 1024 × 1024 bytes).
- Los metadatos se serializan como JSON y los archivos se guardan en nombres internos generados por el servidor.
- `sync.RWMutex` protege el acceso concurrente al almacenamiento local.

## Requisitos pendientes y limitaciones

| Elemento | Estado |
|---|---|
| Cliente y servidor independientes en Go | Implementado |
| Comunicación HTTP real | Implementado |
| Carga, consulta, búsqueda, descarga y eliminación | Implementado |
| Persistencia local de archivos y metadatos | Implementado |
| Validaciones y errores | Implementado |
| Integración con autenticación FastAPI | Implementado en Fase 3 |
| Configuración de IP y puerto para el cliente/servidor | Implementado por variables de entorno. |
| Conectividad real entre sedes/segmentos, rutas y reglas de firewall | No validada en esta entrega individual de programación; depende de la infraestructura de redes. |
| Base de datos relacional, miniaturas y análisis antivirus | Fuera del alcance de este prototipo |
| HTTPS/TLS | Pendiente para despliegue; la demostración local utiliza HTTP. |
| Auditoría persistente de operaciones | Pendiente; actualmente no existe un registro inmutable de login, carga, descarga y eliminación. |
| Política de autorización por operación | Parcial; la ruta administrativa exige rol `admin`, pero las operaciones de imágenes, incluida la eliminación, aceptan cualquier JWT válido. |
| Aislamiento de imágenes por propietario | No implementado; los usuarios autenticados comparten el catálogo de imágenes. |
| Revocación inmediata de JWT | No implementada; los tokens expiran a los 30 minutos. |
| Rate limiting distribuido | No implementado; el contador de intentos se mantiene en memoria del proceso FastAPI. |

## Créditos, autoría, licencia y uso de IA

**Autor:** Sebastián Alexis Cumbal Molineros.  
La presente entrega se desarrolla de forma individual. El autor asume el análisis, programación del cliente y servidor, modelado, validaciones, pruebas y documentación. No se incluyen coautores ni responsables adicionales. La modalidad individual debe quedar registrada y autorizada por el docente.

Se utilizó ChatGPT como herramienta de apoyo para organizar la arquitectura, revisar código y preparar documentación. El autor debe verificar, comprender y poder explicar cada componente del proyecto. El servicio de autenticación está implementado en Python con FastAPI, conforme al alcance de integración del proyecto.

Licencia MIT. Consultar `LICENSE`. Los componentes externos utilizados se declaran en `auth-service/requirements.txt`; el módulo Go utiliza la biblioteca estándar. La imagen de prueba ubicada en `app-go/testdata/` se utiliza únicamente para validar operaciones de carga y lectura.

## Enlaces de entrega

- Repositorio Git: **PENDIENTE: pegar URL pública o con permisos del repositorio.**
- Video demostrativo: **PENDIENTE: pegar URL del video, si la actividad lo solicita.**

El historial de commits debe quedar visible en el repositorio remoto después de publicar la versión final. El ZIP distribuible no sustituye el historial Git.
