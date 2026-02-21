FROM python:3.11-slim-bullseye AS builder

WORKDIR /app

COPY api-gateway/requirements.txt ./requirements.txt
RUN python -m pip install --no-cache-dir --prefix=/usr/local -r requirements.txt

COPY protos /app/protos
RUN python -m grpc_tools.protoc \
    -I/app/protos \
    --python_out=/app/protos \
    --grpc_python_out=/app/protos \
    /app/protos/product.proto /app/protos/supplier.proto

FROM python:3.11-slim-bullseye

WORKDIR /app

COPY --from=builder /usr/local /usr/local
COPY --from=builder /app/protos /app/protos

COPY api-gateway/ ./
COPY api-gateway/requirements.txt ./requirements.txt
RUN python -m pip install --no-cache-dir -r requirements.txt

RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app

USER appuser

ENV PATH=/usr/local/bin:$PATH
ENV PYTHONPATH=/app/protos:/app:/usr/local/lib/python3.11/site-packages:$PYTHONPATH

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

CMD ["python", "main.py"]
