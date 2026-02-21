FROM golang:1.22-alpine AS builder
WORKDIR /app
COPY . .
RUN go mod init log-aggregator && go build -o aggregator .

FROM alpine:latest
WORKDIR /root/
COPY --from=builder /app/aggregator .
CMD ["./aggregator"]