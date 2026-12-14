package security

import (
	"context"
	"crypto/hmac"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"net/http"
	"strings"
	"time"
)

const issuer = "imageflow-auth"

type Claims struct {
	Subject string `json:"sub"`
	Role    string `json:"role"`
	Issuer  string `json:"iss"`
	Expires int64  `json:"exp"`
}

type contextKey string

const claimsKey contextKey = "imageflow_claims"

// Authenticate verifica firma HMAC, emisor, sujeto y expiración del JWT.
func Authenticate(secret string, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		header := r.Header.Get("Authorization")
		if !strings.HasPrefix(header, "Bearer ") {
			writeAuthError(w, http.StatusUnauthorized, "se requiere un token Bearer")
			return
		}
		claims, ok := validateToken(strings.TrimSpace(strings.TrimPrefix(header, "Bearer ")), secret)
		if !ok {
			writeAuthError(w, http.StatusUnauthorized, "token inválido o expirado")
			return
		}
		ctx := context.WithValue(r.Context(), claimsKey, claims)
		next.ServeHTTP(w, r.WithContext(ctx))
	})
}

// RequireRole diferencia autenticación (identidad válida) de autorización (permiso).
func RequireRole(requiredRole string, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		claims, ok := ClaimsFromRequest(r)
		if !ok || claims.Role != requiredRole {
			writeAuthError(w, http.StatusForbidden, "no tienes permisos para acceder a este recurso")
			return
		}
		next.ServeHTTP(w, r)
	})
}

func validateToken(token, secret string) (Claims, bool) {
	var claims Claims
	if token == "" || len(secret) < 32 {
		return claims, false
	}
	parts := strings.Split(token, ".")
	if len(parts) != 3 {
		return claims, false
	}
	var header struct {
		Algorithm string `json:"alg"`
		Type      string `json:"typ"`
	}
	headerBytes, err := base64.RawURLEncoding.DecodeString(parts[0])
	if err != nil || json.Unmarshal(headerBytes, &header) != nil || header.Algorithm != "HS256" || header.Type != "JWT" {
		return claims, false
	}
	mac := hmac.New(sha256.New, []byte(secret))
	_, _ = mac.Write([]byte(parts[0] + "." + parts[1]))
	signature, err := base64.RawURLEncoding.DecodeString(parts[2])
	if err != nil || !hmac.Equal(signature, mac.Sum(nil)) {
		return claims, false
	}
	payload, err := base64.RawURLEncoding.DecodeString(parts[1])
	if err != nil || json.Unmarshal(payload, &claims) != nil {
		return claims, false
	}
	if claims.Subject == "" || claims.Issuer != issuer || claims.Expires <= time.Now().Unix() {
		return claims, false
	}
	if claims.Role != "user" && claims.Role != "admin" {
		return claims, false
	}
	return claims, true
}

func ClaimsFromRequest(r *http.Request) (Claims, bool) {
	claims, ok := r.Context().Value(claimsKey).(Claims)
	return claims, ok
}

func writeAuthError(w http.ResponseWriter, status int, message string) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(map[string]string{"error": message})
}
