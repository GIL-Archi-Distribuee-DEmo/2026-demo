import grpc
from protos import product_pb2, product_pb2_grpc
from app.models import Product
from app.database import async_session
from sqlalchemy import select
from opentelemetry import trace
import logging

logger = logging.getLogger(__name__)
tracer = trace.get_tracer(__name__)

class ProductServicer(product_pb2_grpc.ProductServiceServicer):
    
    async def CreateProduct(self, request, context):
        with tracer.start_as_current_span("create_product"):
            try:
                async with async_session() as session:
                    product = Product(
                        name=request.name,
                        category=request.category,
                        price=request.price,
                        supplier_id=request.supplier_id
                    )
                    session.add(product)
                    await session.commit()
                    await session.refresh(product)
                    
                    logger.info(f"Created product: {product.id}")
                    
                    return product_pb2.Product(
                        id=product.id,
                        name=product.name,
                        category=product.category,
                        price=product.price,
                        supplier_id=product.supplier_id,
                        created_at=product.created_at.isoformat() if product.created_at else "",
                        updated_at=product.updated_at.isoformat() if product.updated_at else ""
                    )
            except Exception as e:
                logger.error(f"Error creating product: {e}")
                context.set_code(grpc.StatusCode.INTERNAL)
                context.set_details(str(e))
                return product_pb2.Product()
    
    async def GetProduct(self, request, context):
        with tracer.start_as_current_span("get_product"):
            try:
                async with async_session() as session:
                    result = await session.execute(
                        select(Product).where(Product.id == request.id)
                    )
                    product = result.scalar_one_or_none()
                    
                    if not product:
                        context.set_code(grpc.StatusCode.NOT_FOUND)
                        context.set_details(f"Product {request.id} not found")
                        return product_pb2.Product()
                    
                    return product_pb2.Product(
                        id=product.id,
                        name=product.name,
                        category=product.category,
                        price=product.price,
                        supplier_id=product.supplier_id,
                        created_at=product.created_at.isoformat() if product.created_at else "",
                        updated_at=product.updated_at.isoformat() if product.updated_at else ""
                    )
            except Exception as e:
                logger.error(f"Error getting product: {e}")
                context.set_code(grpc.StatusCode.INTERNAL)
                context.set_details(str(e))
                return product_pb2.Product()
    
    async def UpdateProduct(self, request, context):
        with tracer.start_as_current_span("update_product"):
            try:
                async with async_session() as session:
                    result = await session.execute(
                        select(Product).where(Product.id == request.id)
                    )
                    product = result.scalar_one_or_none()
                    
                    if not product:
                        context.set_code(grpc.StatusCode.NOT_FOUND)
                        context.set_details(f"Product {request.id} not found")
                        return product_pb2.Product()
                    
                    product.name = request.name
                    product.category = request.category
                    product.price = request.price
                    product.supplier_id = request.supplier_id
                    
                    await session.commit()
                    await session.refresh(product)
                    
                    logger.info(f"Updated product: {product.id}")
                    
                    return product_pb2.Product(
                        id=product.id,
                        name=product.name,
                        category=product.category,
                        price=product.price,
                        supplier_id=product.supplier_id,
                        created_at=product.created_at.isoformat() if product.created_at else "",
                        updated_at=product.updated_at.isoformat() if product.updated_at else ""
                    )
            except Exception as e:
                logger.error(f"Error updating product: {e}")
                context.set_code(grpc.StatusCode.INTERNAL)
                context.set_details(str(e))
                return product_pb2.Product()
    
    async def DeleteProduct(self, request, context):
        with tracer.start_as_current_span("delete_product"):
            try:
                async with async_session() as session:
                    result = await session.execute(
                        select(Product).where(Product.id == request.id)
                    )
                    product = result.scalar_one_or_none()
                    
                    if not product:
                        context.set_code(grpc.StatusCode.NOT_FOUND)
                        context.set_details(f"Product {request.id} not found")
                        return product_pb2.DeleteProductResponse(success=False, message="Not found")
                    
                    await session.delete(product)
                    await session.commit()
                    
                    logger.info(f"Deleted product: {request.id}")
                    
                    return product_pb2.DeleteProductResponse(
                        success=True,
                        message="Product deleted successfully"
                    )
            except Exception as e:
                logger.error(f"Error deleting product: {e}")
                context.set_code(grpc.StatusCode.INTERNAL)
                context.set_details(str(e))
                return product_pb2.DeleteProductResponse(success=False, message=str(e))
    
    async def ListProducts(self, request, context):
        with tracer.start_as_current_span("list_products"):
            try:
                async with async_session() as session:
                    query = select(Product)
                    
                    if request.category:
                        query = query.where(Product.category == request.category)
                    
                    if request.limit > 0:
                        query = query.limit(request.limit)
                    
                    if request.offset > 0:
                        query = query.offset(request.offset)
                    
                    result = await session.execute(query)
                    products = result.scalars().all()
                    
                    return product_pb2.ListProductsResponse(
                        products=[
                            product_pb2.Product(
                                id=p.id,
                                name=p.name,
                                category=p.category,
                                price=p.price,
                                supplier_id=p.supplier_id,
                                created_at=p.created_at.isoformat() if p.created_at else "",
                                updated_at=p.updated_at.isoformat() if p.updated_at else ""
                            )
                            for p in products
                        ],
                        total=len(products)
                    )
            except Exception as e:
                logger.error(f"Error listing products: {e}")
                context.set_code(grpc.StatusCode.INTERNAL)
                context.set_details(str(e))
                return product_pb2.ListProductsResponse()
    
    async def GetProductsBySupplier(self, request, context):
        with tracer.start_as_current_span("get_products_by_supplier"):
            try:
                async with async_session() as session:
                    result = await session.execute(
                        select(Product).where(Product.supplier_id == request.supplier_id)
                    )
                    products = result.scalars().all()
                    
                    return product_pb2.ListProductsResponse(
                        products=[
                            product_pb2.Product(
                                id=p.id,
                                name=p.name,
                                category=p.category,
                                price=p.price,
                                supplier_id=p.supplier_id,
                                created_at=p.created_at.isoformat() if p.created_at else "",
                                updated_at=p.updated_at.isoformat() if p.updated_at else ""
                            )
                            for p in products
                        ],
                        total=len(products)
                    )
            except Exception as e:
                logger.error(f"Error getting products by supplier: {e}")
                context.set_code(grpc.StatusCode.INTERNAL)
                context.set_details(str(e))
                return product_pb2.ListProductsResponse()
