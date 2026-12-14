# Arquitectura de seguridad ImageFlow - Fase 3

```mermaid
flowchart LR
    C[Cliente Go] -->|usuario y contraseña| A[FastAPI Auth :8000]
    A -->|consulta| U[(users.json: hash Argon2id + rol)]
    A -->|JWT HS256, 30 min| C
    C -->|Authorization: Bearer JWT| G[Servidor Go :8080]
    G -->|valida firma, issuer y exp| M[Middleware de autenticación]
    M -->|rol user| I[API de imágenes]
    M -->|rol admin| R[Recurso administrativo]
    I --> S[(Imágenes + metadata.json)]
```

FastAPI autentica y emite tokens. Go verifica el token localmente con el mismo secreto compartido. No se transmite la contraseña a Go ni se guarda el token en disco por la aplicación de consola.
