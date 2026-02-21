from aiokafka import AIOKafkaConsumer
import json
import os
import logging
from opentelemetry import trace

logger = logging.getLogger(__name__)
tracer = trace.get_tracer(__name__)

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
KAFKA_TOPIC = "fournisseurs-events"
KAFKA_GROUP_ID = "products-service-group"

async def start_kafka_consumer():
    """Start Kafka consumer for supplier events"""
    consumer = AIOKafkaConsumer(
        KAFKA_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        group_id=KAFKA_GROUP_ID,
        value_deserializer=lambda m: json.loads(m.decode('utf-8')),
        auto_offset_reset='earliest',
        enable_auto_commit=True
    )
    
    await consumer.start()
    logger.info(f"Kafka consumer started, listening to topic: {KAFKA_TOPIC}")
    
    try:
        async for msg in consumer:
            with tracer.start_as_current_span("process_kafka_message"):
                try:
                    event = msg.value
                    event_type = event.get("event_type")
                    supplier_data = event.get("data", {})
                    
                    logger.info(f"Received event: {event_type} for supplier: {supplier_data.get('id')}")
                    
                    if event_type == "SupplierCreated":
                        await handle_supplier_created(supplier_data)
                    elif event_type == "SupplierUpdated":
                        await handle_supplier_updated(supplier_data)
                    elif event_type == "SupplierDeleted":
                        await handle_supplier_deleted(supplier_data)
                    else:
                        logger.warning(f"Unknown event type: {event_type}")
                        
                except Exception as e:
                    logger.error(f"Error processing Kafka message: {e}")
    finally:
        await consumer.stop()
        logger.info("Kafka consumer stopped")

async def handle_supplier_created(supplier_data):
    """Handle supplier created event"""
    logger.info(f"Supplier created: {supplier_data.get('name')}")
    # Could update local cache, send notifications, etc.
    pass

async def handle_supplier_updated(supplier_data):
    """Handle supplier updated event"""
    logger.info(f"Supplier updated: {supplier_data.get('id')}")
    # Could update local cache with new supplier information
    pass

async def handle_supplier_deleted(supplier_data):
    """Handle supplier deleted event"""
    supplier_id = supplier_data.get('id')
    logger.info(f"Supplier deleted: {supplier_id}")
    
    # Mark products as orphaned or reassign them
    from app.database import async_session
    from app.models import Product
    from sqlalchemy import select, update
    
    async with async_session() as session:
        # Example: Mark products with deleted supplier (or delete them)
        await session.execute(
            update(Product)
            .where(Product.supplier_id == supplier_id)
            .values(supplier_id="DELETED")
        )
        await session.commit()
        logger.info(f"Updated products for deleted supplier: {supplier_id}")
