package client

import (
	"encoding/json"
	"fmt"
	"net/http"
	"net/url"
	"strings"
	"time"
)

type tokenResponse struct {
	AccessToken string `json:"access_token"`
	TokenType   string `json:"token_type"`
	ExpiresIn   int    `json:"expires_in"`
}

// Authenticate intercambia credenciales por un JWT emitido por FastAPI.
func Authenticate(authURL, username, password string) (string, error) {
	form := url.Values{}
	form.Set("username", username)
	form.Set("password", password)
	request, err := http.NewRequest(http.MethodPost, strings.TrimRight(authURL, "/")+"/auth/token", strings.NewReader(form.Encode()))
	if err != nil {
		return "", err
	}
	request.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	response, err := (&http.Client{Timeout: 10 * time.Second}).Do(request)
	if err != nil {
		return "", fmt.Errorf("no se pudo conectar con FastAPI: %w", err)
	}
	defer response.Body.Close()
	if response.StatusCode != http.StatusOK {
		return "", fmt.Errorf("autenticación rechazada por FastAPI: %s", response.Status)
	}
	var result tokenResponse
	if err := json.NewDecoder(response.Body).Decode(&result); err != nil {
		return "", fmt.Errorf("respuesta de autenticación inválida: %w", err)
	}
	if result.AccessToken == "" || result.TokenType != "bearer" {
		return "", fmt.Errorf("FastAPI no devolvió un token Bearer válido")
	}
	return result.AccessToken, nil
}
