import grpc
from concurrent import futures
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../'))

from protos import supplier_pb2, supplier_pb2_grpc
from app.services.supplier_service import SupplierServicer
from opentelemetry.instrumentation.grpc import GrpcInstrumentorServer
import logging

logger = logging.getLogger(__name__)

async def serve_grpc():
    try:
        GrpcInstrumentorServer().instrument()  # Must be before server creation

        server = grpc.aio.server(futures.ThreadPoolExecutor(max_workers=10))

        supplier_pb2_grpc.add_SupplierServiceServicer_to_server(
            SupplierServicer(), server
        )

        listen_addr = "[::]:50052"
        server.add_insecure_port(listen_addr)

        logger.info(f"Starting gRPC server on {listen_addr}")
        await server.start()
        logger.info("gRPC server started successfully on port 50052")

        await server.wait_for_termination()
    except Exception as e:
        logger.exception(f"gRPC server failed: {e}")
        raise