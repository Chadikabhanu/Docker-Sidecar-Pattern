# Sidecar Pattern Implementation

## Overview
This project demonstrates centralized logging and metrics using the sidecar pattern in Docker.

## Services
1. **App Service**: Generic Go service (User, Product, Order).
2. **Logging Sidecar**: Python script that tails logs and forwards them to the aggregator.
3. **Metrics Sidecar**: Python script that scrapes app metrics, adds labels, and exposes them.
4. **Log Aggregator**: Mock service to receive logs.

## Usage
1. Run `docker-compose up --build`
2. Verify Logs: `curl http://localhost:8080/logs`
3. Verify Metrics: `curl http://localhost:9101/metrics`