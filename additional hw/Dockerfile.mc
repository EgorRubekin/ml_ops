FROM golang:1.24-alpine AS builder
ENV CGO_ENABLED=0
RUN go install github.com/minio/mc@RELEASE.2025-04-16T18-13-26Z
FROM alpine:3.21
COPY --from=builder /go/bin/mc /usr/bin/mc
ENTRYPOINT ["/usr/bin/mc"]
