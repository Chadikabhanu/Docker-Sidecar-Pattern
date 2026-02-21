package main

import (
	"fmt"
	"log/slog"
	"net/http"
	"os"
	"time"
)

var (
	serviceName = getEnv("SERVICE_NAME", "unknown-service")
	logFile     = "/var/log/app/app.log"
)

func main() {
	// 1. Setup File Logging
	f, err := os.OpenFile(logFile, os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0644)
	if err != nil {
		panic(err)
	}
	defer f.Close()

	// 2. Configure JSON Handler
	logger := slog.New(slog.NewJSONHandler(f, &slog.HandlerOptions{
		Level: slog.LevelInfo,
		ReplaceAttr: func(groups []string, a slog.Attr) slog.Attr {
			// Force ISO 8601 Timestamp
			if a.Key == slog.TimeKey {
				return slog.Attr{Key: "timestamp", Value: slog.StringValue(a.Value.Time().Format(time.RFC3339))}
			}
			// Rename 'msg' to 'message' (Fix for empty logs)
			if a.Key == slog.MessageKey {
				return slog.Attr{Key: "message", Value: a.Value}
			}
			return a
		},
	}))
	slog.SetDefault(logger)

	// 3. Define Endpoints
	http.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusOK)
		w.Write([]byte("OK"))
	})

	http.HandleFunc("/metrics", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "text/plain")
		fmt.Fprintf(w, "# HELP http_requests_total The total number of HTTP requests.\n")
		fmt.Fprintf(w, "# TYPE http_requests_total counter\n")
		fmt.Fprintf(w, "http_requests_total{method=\"GET\",path=\"/metrics\"} %d\n", time.Now().Second())
	})

	// 4. Simulate Background Traffic
	go func() {
		for {
			slog.Info("processing request", "action", "keep-alive")
			time.Sleep(5 * time.Second)
		}
	}()

	// 5. Start Server
	port := getEnv("PORT", "8080")
	fmt.Printf("Starting %s on port %s\n", serviceName, port)
	http.ListenAndServe(":"+port, nil)
}

func getEnv(key, fallback string) string {
	if value, ok := os.LookupEnv(key); ok {
		return value
	}
	return fallback
}
