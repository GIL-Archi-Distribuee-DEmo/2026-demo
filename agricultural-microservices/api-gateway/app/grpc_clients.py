import asyncio
import grpc
from protos import product_pb2, product_pb2_grpc, supplier_pb2, supplier_pb2_grpc
from typing import List, Optional
import os
import logging

logger = logging.getLogger(__name__)

PRODUCTS_SERVICE_HOST = os.getenv("PRODUCTS_SERVICE_HOST", "localhost:50051")
SUPPLIERS_SERVICE_HOST = os.getenv("SUPPLIERS_SERVICE_HOST", "localhost:50052")

# gRPC channel options: enable keepalive and set reconnect backoff
_GRPC_OPTIONS = [
    # Use the dns resolver explicitly so container hostnames resolve correctly
    ("grpc.default_authority", ""),
    # Reconnect backoff
    ("grpc.initial_reconnect_backoff_ms", 1000),
    ("grpc.max_reconnect_backoff_ms", 10000),
    ("grpc.min_reconnect_backoff_ms", 1000),
    # Keepalive: detect dead connections
    ("grpc.keepalive_time_ms", 10000),
    ("grpc.keepalive_timeout_ms", 5000),
    ("grpc.keepalive_permit_without_calls", True),
    ("grpc.http2.max_pings_without_data", 0),
]


class ProductClient:
    def __init__(self):
        self._channel: Optional[grpc.aio.Channel] = None
        self._stub: Optional[product_pb2_grpc.ProductServiceStub] = None
        self._lock = asyncio.Lock()

    async def _get_stub(self) -> product_pb2_grpc.ProductServiceStub:
        async with self._lock:
            if self._stub is None:
                self._channel = grpc.aio.insecure_channel(
                    PRODUCTS_SERVICE_HOST,
                    options=_GRPC_OPTIONS,
                )
                self._stub = product_pb2_grpc.ProductServiceStub(self._channel)
        return self._stub

    async def close(self):
        async with self._lock:
            if self._channel:
                await self._channel.close()
                self._channel = None
                self._stub = None

    async def create_product(self, input_data):
        try:
            request = product_pb2.CreateProductRequest(
                name=input_data.name,
                category=input_data.category,
                price=input_data.price,
                supplier_id=input_data.supplier_id,
            )
            response = await (await self._get_stub()).CreateProduct(request)
            return self._proto_to_dict(response)
        except grpc.RpcError as e:
            logger.error(f"gRPC error creating product: {e}")
            raise

    async def get_product(self, product_id: str):
        try:
            request = product_pb2.GetProductRequest(id=product_id)
            response = await (await self._get_stub()).GetProduct(request)
            return self._proto_to_dict(response)
        except grpc.RpcError as e:
            logger.error(f"gRPC error getting product: {e}")
            return None

    async def update_product(self, product_id: str, input_data):
        try:
            request = product_pb2.UpdateProductRequest(
                id=product_id,
                name=input_data.name,
                category=input_data.category,
                price=input_data.price,
                supplier_id=input_data.supplier_id,
            )
            response = await (await self._get_stub()).UpdateProduct(request)
            return self._proto_to_dict(response)
        except grpc.RpcError as e:
            logger.error(f"gRPC error updating product: {e}")
            raise

    async def delete_product(self, product_id: str) -> bool:
        try:
            request = product_pb2.DeleteProductRequest(id=product_id)
            response = await (await self._get_stub()).DeleteProduct(request)
            return response.success
        except grpc.RpcError as e:
            logger.error(f"gRPC error deleting product: {e}")
            return False

    async def list_products(self, category: Optional[str] = None, limit: int = 10) -> List:
        try:
            request = product_pb2.ListProductsRequest(
                category=category or "",
                limit=limit,
            )
            response = await (await self._get_stub()).ListProducts(request)
            return [self._proto_to_dict(p) for p in response.products]
        except grpc.RpcError as e:
            logger.error(f"gRPC error listing products: {e}")
            return []

    async def get_products_by_supplier(self, supplier_id: str) -> List:
        try:
            request = product_pb2.GetProductsBySupplierRequest(supplier_id=supplier_id)
            response = await (await self._get_stub()).GetProductsBySupplier(request)
            return [self._proto_to_dict(p) for p in response.products]
        except grpc.RpcError as e:
            logger.error(f"gRPC error getting products by supplier: {e}")
            return []

    def _proto_to_dict(self, proto_obj):
        return {
            "id": proto_obj.id,
            "name": proto_obj.name,
            "category": proto_obj.category,
            "price": proto_obj.price,
            "supplier_id": proto_obj.supplier_id,
            "created_at": proto_obj.created_at,
            "updated_at": proto_obj.updated_at,
        }


class SupplierClient:
    def __init__(self):
        self._channel: Optional[grpc.aio.Channel] = None
        self._stub: Optional[supplier_pb2_grpc.SupplierServiceStub] = None
        self._lock = asyncio.Lock()

    async def _get_stub(self) -> supplier_pb2_grpc.SupplierServiceStub:
        async with self._lock:
            if self._stub is None:
                self._channel = grpc.aio.insecure_channel(
                    SUPPLIERS_SERVICE_HOST,
                    options=_GRPC_OPTIONS,
                )
                self._stub = supplier_pb2_grpc.SupplierServiceStub(self._channel)
        return self._stub

    async def close(self):
        async with self._lock:
            if self._channel:
                await self._channel.close()
                self._channel = None
                self._stub = None

    async def create_supplier(self, input_data):
        try:
            request = supplier_pb2.CreateSupplierRequest(
                name=input_data.name,
                address=input_data.address,
                contact=input_data.contact,
                email=input_data.email,
            )
            response = await (await self._get_stub()).CreateSupplier(request)
            return self._proto_to_dict(response)
        except grpc.RpcError as e:
            logger.error(f"gRPC error creating supplier: {e}")
            raise

    async def get_supplier(self, supplier_id: str):
        try:
            request = supplier_pb2.GetSupplierRequest(id=supplier_id)
            response = await (await self._get_stub()).GetSupplier(request)
            return self._proto_to_dict(response)
        except grpc.RpcError as e:
            logger.error(f"gRPC error getting supplier: {e}")
            return None

    async def update_supplier(self, supplier_id: str, input_data):
        try:
            request = supplier_pb2.UpdateSupplierRequest(
                id=supplier_id,
                name=input_data.name,
                address=input_data.address,
                contact=input_data.contact,
                email=input_data.email,
            )
            response = await (await self._get_stub()).UpdateSupplier(request)
            return self._proto_to_dict(response)
        except grpc.RpcError as e:
            logger.error(f"gRPC error updating supplier: {e}")
            raise

    async def delete_supplier(self, supplier_id: str) -> bool:
        try:
            request = supplier_pb2.DeleteSupplierRequest(id=supplier_id)
            response = await (await self._get_stub()).DeleteSupplier(request)
            return response.success
        except grpc.RpcError as e:
            logger.error(f"gRPC error deleting supplier: {e}")
            return False

    async def list_suppliers(self, limit: int = 10) -> List:
        try:
            request = supplier_pb2.ListSuppliersRequest(limit=limit)
            response = await (await self._get_stub()).ListSuppliers(request)
            return [self._proto_to_dict(s) for s in response.suppliers]
        except grpc.RpcError as e:
            logger.error(f"gRPC error listing suppliers: {e}")
            return []

    def _proto_to_dict(self, proto_obj):
        return {
            "id": proto_obj.id,
            "name": proto_obj.name,
            "address": proto_obj.address,
            "contact": proto_obj.contact,
            "email": proto_obj.email,
            "created_at": proto_obj.created_at,
            "updated_at": proto_obj.updated_at,
        }


# Global instances — channels are created lazily inside the running event loop
product_client = ProductClient()
supplier_client = SupplierClient()