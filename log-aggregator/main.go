package main

import (
	"encoding/json"
	"fmt"
	"net/http"
	"sync"
)

type LogEntry struct {
	Level       string `json:"level"`
	Message     string `json:"message"`
	ServiceName string `json:"service_name"`
	Environment string `json:"environment"`
}

var (
	logs []LogEntry
	mu   sync.Mutex
)

func main() {
	http.HandleFunc("/logs", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodPost {
			var entry LogEntry
			if err := json.NewDecoder(r.Body).Decode(&entry); err != nil {
				http.Error(w, "Invalid JSON", http.StatusBadRequest)
				return
			}
			mu.Lock()
			logs = append(logs, entry)
			if len(logs) > 10 {
				logs = logs[1:] 
			}
			fmt.Printf("Received: %s | %s\n", entry.ServiceName, entry.Message)
			mu.Unlock()
			w.WriteHeader(http.StatusAccepted)
		} else if r.Method == http.MethodGet {
			mu.Lock()
			defer mu.Unlock()
			w.Header().Set("Content-Type", "application/json")
			json.NewEncoder(w).Encode(logs)
		}
	})
	fmt.Println("Aggregator running on :8080")
	http.ListenAndServe(":8080", nil)
}