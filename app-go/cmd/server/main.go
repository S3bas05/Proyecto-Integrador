package main

import (
	"errors"
	"log"
	"net"
	"net/http"
	"os"
	"time"

	"imageflow/app-go/internal/services"
	"imageflow/app-go/internal/storage"
	"imageflow/app-go/internal/transport"
)

func main() {
	host := envOrDefault("IMAGEFLOW_HOST", "0.0.0.0")
	port := envOrDefault("IMAGEFLOW_PORT", "8080")
	dataDir := envOrDefault("IMAGEFLOW_DATA_DIR", "./data")
	jwtSecret := os.Getenv("IMAGEFLOW_JWT_SECRET")
	if len(jwtSecret) < 32 {
		log.Fatal("IMAGEFLOW_JWT_SECRET debe tener al menos 32 bytes y coincidir con el servicio FastAPI")
	}

	imageStorage, err := storage.NewLocalStorage(dataDir)
	if err != nil {
		log.Fatalf("No se pudo preparar el almacenamiento: %v", err)
	}

	imageService := services.NewImageService(imageStorage)
	server := &http.Server{
		Addr:              net.JoinHostPort(host, port),
		Handler:           transport.NewServer(imageService, jwtSecret),
		ReadHeaderTimeout: 5 * time.Second,
		IdleTimeout:       60 * time.Second,
	}

	log.Printf("ImageFlow Server iniciado en %s:%s", host, port)
	log.Printf("Directorio de datos: %s", dataDir)
	log.Println("Endpoint de prueba: GET /health")
	log.Println("API de imágenes protegida con JWT: /api/v1/images")
	log.Println("Ruta de administración: GET /api/v1/admin/security-status (rol admin)")

	if err := server.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
		log.Fatalf("Error al iniciar el servidor: %v", err)
	}
}

func envOrDefault(key, fallback string) string {
	if value := os.Getenv(key); value != "" {
		return value
	}
	return fallback
}
