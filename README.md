# Centralized Logging and Metrics: Sidecar Pattern Demo

This project demonstrates the **Sidecar Pattern** by implementing centralized logging and metrics collection for a multi-service architecture using Docker Compose.

## 🏗️ Architecture Overview

The system consists of three application services (`user-service`, `product-service`, `order-service`). Each application service is paired with two sidecars:
1.  **Logging Sidecar:** Tails the application's local log file, enriches the JSON entries with `service_name` and `environment`, and forwards them to a centralized aggregator.
2.  **Metrics Sidecar:** Periodically scrapes the application's raw `/metrics` endpoint, injects identifying labels, and exposes them on a dedicated port for Prometheus to consume.

*Crucially, the application code remains completely agnostic to the observability infrastructure, adhering to the principle of separation of concerns.*

## 🚀 Setup and Execution

### Prerequisites
* Docker and Docker Compose installed.

### Running the Stack
1. Clone the repository and navigate to the project directory.
2. Build and start the containers in detached mode:
   ```bash
   docker-compose up --build -d