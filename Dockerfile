FROM rust:1.83-slim AS builder
WORKDIR /app
COPY Cargo.toml Cargo.lock ./
COPY src ./src
COPY static ./static
RUN cargo build --release

FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=builder /app/target/release/radar-chat /app/radar-chat
COPY --from=builder /app/static /app/static
ENV PORT=3000
EXPOSE 3000
CMD ["/app/radar-chat"]
