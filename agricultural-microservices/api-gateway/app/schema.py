import strawberry
from typing import List, Optional
from app.grpc_clients import product_client, supplier_client
import logging

logger = logging.getLogger(__name__)

@strawberry.type
class Product:
    id: str
    name: str
    category: str
    price: float
    supplier_id: str
    created_at: str
    updated_at: str
    
    @strawberry.field
    async def supplier(self) -> Optional["Supplier"]:
        """Fetch supplier for this product"""
        return await supplier_client.get_supplier(self.supplier_id)

@strawberry.type
class Supplier:
    id: str
    name: str
    address: str
    contact: str
    email: str
    created_at: str
    updated_at: str
    
    @strawberry.field
    async def products(self) -> List[Product]:
        """Fetch products for this supplier"""
        return await product_client.get_products_by_supplier(self.id)

@strawberry.input
class ProductInput:
    name: str
    category: str
    price: float
    supplier_id: str

@strawberry.input
class SupplierInput:
    name: str
    address: str
    contact: str
    email: str

@strawberry.type
class Query:
    @strawberry.field
    async def product(self, id: str) -> Optional[Product]:
        """Get a product by ID"""
        return await product_client.get_product(id)
    
    @strawberry.field
    async def products(
        self,
        category: Optional[str] = None,
        limit: int = 10
    ) -> List[Product]:
        """List products with optional filtering"""
        return await product_client.list_products(category=category, limit=limit)
    
    @strawberry.field
    async def supplier(self, id: str) -> Optional[Supplier]:
        """Get a supplier by ID"""
        return await supplier_client.get_supplier(id)
    
    @strawberry.field
    async def suppliers(self, limit: int = 10) -> List[Supplier]:
        """List suppliers"""
        return await supplier_client.list_suppliers(limit=limit)

@strawberry.type
class Mutation:
    @strawberry.mutation
    async def create_product(self, input: ProductInput) -> Product:
        """Create a new product"""
        return await product_client.create_product(input)
    
    @strawberry.mutation
    async def update_product(self, id: str, input: ProductInput) -> Product:
        """Update an existing product"""
        return await product_client.update_product(id, input)
    
    @strawberry.mutation
    async def delete_product(self, id: str) -> bool:
        """Delete a product"""
        return await product_client.delete_product(id)
    
    @strawberry.mutation
    async def create_supplier(self, input: SupplierInput) -> Supplier:
        """Create a new supplier"""
        return await supplier_client.create_supplier(input)
    
    @strawberry.mutation
    async def update_supplier(self, id: str, input: SupplierInput) -> Supplier:
        """Update an existing supplier"""
        return await supplier_client.update_supplier(id, input)
    
    @strawberry.mutation
    async def delete_supplier(self, id: str) -> bool:
        """Delete a supplier"""
        return await supplier_client.delete_supplier(id)

schema = strawberry.Schema(query=Query, mutation=Mutation)
