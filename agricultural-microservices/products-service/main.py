from fastapi import FastAPI
from contextlib import asynccontextmanager
import asyncio
from app.grpc.server import serve_grpc
from app.kafka.consumer import start_kafka_consumer
from app.database import init_db
from app.observability import setup_observability
import logging

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Products Service...")
    
    # Initialize observability
    setup_observability("products-service")
    
    # Initialize database
    await init_db()
    
    # Start gRPC server in background
    grpc_task = asyncio.create_task(serve_grpc())
    
    # Start Kafka consumer in background
    kafka_task = asyncio.create_task(start_kafka_consumer())
    
    logger.info("Products Service started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Products Service...")
    grpc_task.cancel()
    kafka_task.cancel()
    
    try:
        await grpc_task
    except asyncio.CancelledError:
        pass
    
    try:
        await kafka_task
    except asyncio.CancelledError:
        pass

app = FastAPI(
    title="Products Service",
    description="Microservice for managing agricultural products",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "products"}

@app.get("/ready")
async def readiness_check():
    # Check database connection, Kafka connection, etc.
    return {"status": "ready", "service": "products"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
