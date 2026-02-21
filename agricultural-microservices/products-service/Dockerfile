# Multi-stage build for Products Service
FROM python:3.11-slim-bullseye AS builder

WORKDIR /app

# Install dependencies
# Use path relative to repo root (build context set to ..)
COPY products-service/requirements.txt ./requirements.txt
RUN python -m pip install --no-cache-dir --prefix=/usr/local -r requirements.txt

# Generate gRPC code
COPY protos /app/protos
RUN python -m grpc_tools.protoc \
    -I/app/protos \
    --python_out=/app/protos \
    --grpc_python_out=/app/protos \
    /app/protos/product.proto

# Final stage
FROM python:3.11-slim-bullseye

WORKDIR /app

# Copy dependencies from builder
COPY --from=builder /usr/local /usr/local
COPY --from=builder /app/protos /app/protos

# Copy application code (only service files)
COPY products-service/ ./
COPY products-service/requirements.txt ./requirements.txt
RUN python -m pip install --no-cache-dir -r requirements.txt
# (removed forced protobuf 6.x install to avoid dependency conflicts with grpcio-tools)

# Create non-root user
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app

USER appuser

# Update PATH
ENV PATH=/usr/local/bin:$PATH
ENV PYTHONPATH=/app/protos:/app:/usr/local/lib/python3.11/site-packages:$PYTHONPATH

# Expose ports
EXPOSE 8000 50051

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run application
CMD ["python", "main.py"]
