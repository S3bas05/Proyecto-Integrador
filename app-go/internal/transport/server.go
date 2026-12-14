package transport

import (
	"encoding/json"
	"net/http"

	"imageflow/app-go/internal/handlers"
	"imageflow/app-go/internal/security"
	"imageflow/app-go/internal/services"
)

func NewServer(imageService *services.ImageService, jwtSecret string) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /health", healthHandler)

	protected := http.NewServeMux()
	handlers.NewImageHandler(imageService).Register(protected)
	protected.Handle("GET /api/v1/admin/security-status", security.RequireRole("admin", http.HandlerFunc(adminStatusHandler)))
	mux.Handle("/api/v1/", security.Authenticate(jwtSecret, protected))
	return mux
}

func healthHandler(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	_ = json.NewEncoder(w).Encode(map[string]string{"service": "ImageFlow API", "status": "ok"})
}

func adminStatusHandler(w http.ResponseWriter, _ *http.Request) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	_ = json.NewEncoder(w).Encode(map[string]string{"access": "granted", "role": "admin", "service": "ImageFlow"})
}
