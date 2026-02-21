import grpc
from concurrent import futures
import sys
import os

# Add parent directory to path for proto imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../'))

from protos import product_pb2, product_pb2_grpc
from app.services.product_service import ProductServicer
from opentelemetry.instrumentation.grpc import GrpcInstrumentorServer
import logging

logger = logging.getLogger(__name__)

async def serve_grpc():
    """Start gRPC server"""
    server = grpc.aio.server(futures.ThreadPoolExecutor(max_workers=10))
    
    # Add service
    product_pb2_grpc.add_ProductServiceServicer_to_server(
        ProductServicer(), server
    )
    
    # Instrument with OpenTelemetry
    GrpcInstrumentorServer().instrument_server(server)
    
    listen_addr = "[::]:50051"
    server.add_insecure_port(listen_addr)
    
    logger.info(f"Starting gRPC server on {listen_addr}")
    await server.start()
    
    try:
        await server.wait_for_termination()
    except KeyboardInterrupt:
        await server.stop(grace=5)
