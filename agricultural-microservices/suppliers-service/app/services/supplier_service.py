import grpc
from protos import supplier_pb2, supplier_pb2_grpc
from app.models import Supplier
from app.database import async_session
from app.kafka.producer import publish_supplier_event
from sqlalchemy import select
from opentelemetry import trace
import logging

logger = logging.getLogger(__name__)
tracer = trace.get_tracer(__name__)

class SupplierServicer(supplier_pb2_grpc.SupplierServiceServicer):
    
    async def CreateSupplier(self, request, context):
        with tracer.start_as_current_span("create_supplier"):
            try:
                async with async_session() as session:
                    supplier = Supplier(
                        name=request.name,
                        address=request.address,
                        contact=request.contact,
                        email=request.email
                    )
                    session.add(supplier)
                    await session.commit()
                    await session.refresh(supplier)
                    
                    logger.info(f"Created supplier: {supplier.id}")
                    
                    # Publish event to Kafka
                    await publish_supplier_event("SupplierCreated", supplier.to_dict())
                    
                    return supplier_pb2.Supplier(
                        id=supplier.id,
                        name=supplier.name,
                        address=supplier.address,
                        contact=supplier.contact,
                        email=supplier.email,
                        created_at=supplier.created_at.isoformat() if supplier.created_at else "",
                        updated_at=supplier.updated_at.isoformat() if supplier.updated_at else ""
                    )
            except Exception as e:
                logger.error(f"Error creating supplier: {e}")
                context.set_code(grpc.StatusCode.INTERNAL)
                context.set_details(str(e))
                return supplier_pb2.Supplier()
    
    async def GetSupplier(self, request, context):
        with tracer.start_as_current_span("get_supplier"):
            try:
                async with async_session() as session:
                    result = await session.execute(
                        select(Supplier).where(Supplier.id == request.id)
                    )
                    supplier = result.scalar_one_or_none()
                    
                    if not supplier:
                        context.set_code(grpc.StatusCode.NOT_FOUND)
                        context.set_details(f"Supplier {request.id} not found")
                        return supplier_pb2.Supplier()
                    
                    return supplier_pb2.Supplier(
                        id=supplier.id,
                        name=supplier.name,
                        address=supplier.address,
                        contact=supplier.contact,
                        email=supplier.email,
                        created_at=supplier.created_at.isoformat() if supplier.created_at else "",
                        updated_at=supplier.updated_at.isoformat() if supplier.updated_at else ""
                    )
            except Exception as e:
                logger.error(f"Error getting supplier: {e}")
                context.set_code(grpc.StatusCode.INTERNAL)
                context.set_details(str(e))
                return supplier_pb2.Supplier()
    
    async def UpdateSupplier(self, request, context):
        with tracer.start_as_current_span("update_supplier"):
            try:
                async with async_session() as session:
                    result = await session.execute(
                        select(Supplier).where(Supplier.id == request.id)
                    )
                    supplier = result.scalar_one_or_none()
                    
                    if not supplier:
                        context.set_code(grpc.StatusCode.NOT_FOUND)
                        context.set_details(f"Supplier {request.id} not found")
                        return supplier_pb2.Supplier()
                    
                    supplier.name = request.name
                    supplier.address = request.address
                    supplier.contact = request.contact
                    supplier.email = request.email
                    
                    await session.commit()
                    await session.refresh(supplier)
                    
                    logger.info(f"Updated supplier: {supplier.id}")
                    
                    # Publish event to Kafka
                    await publish_supplier_event("SupplierUpdated", supplier.to_dict())
                    
                    return supplier_pb2.Supplier(
                        id=supplier.id,
                        name=supplier.name,
                        address=supplier.address,
                        contact=supplier.contact,
                        email=supplier.email,
                        created_at=supplier.created_at.isoformat() if supplier.created_at else "",
                        updated_at=supplier.updated_at.isoformat() if supplier.updated_at else ""
                    )
            except Exception as e:
                logger.error(f"Error updating supplier: {e}")
                context.set_code(grpc.StatusCode.INTERNAL)
                context.set_details(str(e))
                return supplier_pb2.Supplier()
    
    async def DeleteSupplier(self, request, context):
        with tracer.start_as_current_span("delete_supplier"):
            try:
                async with async_session() as session:
                    result = await session.execute(
                        select(Supplier).where(Supplier.id == request.id)
                    )
                    supplier = result.scalar_one_or_none()
                    
                    if not supplier:
                        context.set_code(grpc.StatusCode.NOT_FOUND)
                        context.set_details(f"Supplier {request.id} not found")
                        return supplier_pb2.DeleteSupplierResponse(success=False, message="Not found")
                    
                    supplier_data = supplier.to_dict()
                    
                    await session.delete(supplier)
                    await session.commit()
                    
                    logger.info(f"Deleted supplier: {request.id}")
                    
                    # Publish event to Kafka
                    await publish_supplier_event("SupplierDeleted", supplier_data)
                    
                    return supplier_pb2.DeleteSupplierResponse(
                        success=True,
                        message="Supplier deleted successfully"
                    )
            except Exception as e:
                logger.error(f"Error deleting supplier: {e}")
                context.set_code(grpc.StatusCode.INTERNAL)
                context.set_details(str(e))
                return supplier_pb2.DeleteSupplierResponse(success=False, message=str(e))
    
    async def ListSuppliers(self, request, context):
        with tracer.start_as_current_span("list_suppliers"):
            try:
                async with async_session() as session:
                    query = select(Supplier)
                    
                    if request.limit > 0:
                        query = query.limit(request.limit)
                    
                    if request.offset > 0:
                        query = query.offset(request.offset)
                    
                    result = await session.execute(query)
                    suppliers = result.scalars().all()
                    
                    return supplier_pb2.ListSuppliersResponse(
                        suppliers=[
                            supplier_pb2.Supplier(
                                id=s.id,
                                name=s.name,
                                address=s.address,
                                contact=s.contact,
                                email=s.email,
                                created_at=s.created_at.isoformat() if s.created_at else "",
                                updated_at=s.updated_at.isoformat() if s.updated_at else ""
                            )
                            for s in suppliers
                        ],
                        total=len(suppliers)
                    )
            except Exception as e:
                logger.error(f"Error listing suppliers: {e}")
                context.set_code(grpc.StatusCode.INTERNAL)
                context.set_details(str(e))
                return supplier_pb2.ListSuppliersResponse()
