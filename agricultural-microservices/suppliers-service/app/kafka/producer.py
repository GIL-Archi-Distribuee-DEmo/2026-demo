from aiokafka import AIOKafkaProducer
import json
import os
import logging
from datetime import datetime
from opentelemetry import trace

logger = logging.getLogger(__name__)
tracer = trace.get_tracer(__name__)

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
KAFKA_TOPIC = "fournisseurs-events"

_producer = None

async def get_kafka_producer():
    """Get or create Kafka producer"""
    global _producer
    if _producer is None:
        _producer = AIOKafkaProducer(
            bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        await _producer.start()
        logger.info("Kafka producer started")
    return _producer

async def publish_supplier_event(event_type: str, supplier_data: dict):
    """Publish supplier event to Kafka"""
    with tracer.start_as_current_span("publish_supplier_event"):
        try:
            producer = await get_kafka_producer()
            
            event = {
                "event_type": event_type,
                "timestamp": datetime.utcnow().isoformat(),
                "data": supplier_data
            }
            
            await producer.send_and_wait(KAFKA_TOPIC, event)
            logger.info(f"Published event: {event_type} for supplier: {supplier_data.get('id')}")
            
        except Exception as e:
            logger.error(f"Error publishing event to Kafka: {e}")
            raise

async def close_kafka_producer():
    """Close Kafka producer"""
    global _producer
    if _producer is not None:
        await _producer.stop()
        _producer = None
        logger.info("Kafka producer stopped")
