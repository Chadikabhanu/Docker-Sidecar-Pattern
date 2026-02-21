FROM golang:1.22-alpine AS builder
WORKDIR /app
COPY . .
RUN go mod init app-service && go build -o app .

FROM alpine:latest
WORKDIR /root/
COPY --from=builder /app/app .
RUN mkdir -p /var/log/app
CMD ["./app"]