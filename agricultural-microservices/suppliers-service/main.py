from fastapi import FastAPI
from contextlib import asynccontextmanager
import asyncio
from app.grpc.server import serve_grpc
from app.database import init_db
from app.observability import setup_observability
import logging

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Suppliers Service...")
    
    # Initialize observability
    setup_observability("suppliers-service")
    
    # Initialize database
    await init_db()
    
    # Start gRPC server in background
    grpc_task = asyncio.create_task(serve_grpc())
    
    logger.info("Suppliers Service started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Suppliers Service...")
    grpc_task.cancel()
    
    try:
        await grpc_task
    except asyncio.CancelledError:
        pass

app = FastAPI(
    title="Suppliers Service",
    description="Microservice for managing agricultural suppliers",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "suppliers"}

@app.get("/ready")
async def readiness_check():
    return {"status": "ready", "service": "suppliers"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
