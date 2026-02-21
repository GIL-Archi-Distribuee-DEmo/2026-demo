from opentelemetry import trace, metrics
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
# SQLAlchemyInstrumentor may not be installed in every environment (e.g. gateway-only)
try:
    from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
    _HAS_SQLALCHEMY = True
except Exception:
    SQLAlchemyInstrumentor = None
    _HAS_SQLALCHEMY = False
from opentelemetry.instrumentation.grpc import GrpcInstrumentorServer
from opentelemetry.instrumentation.logging import LoggingInstrumentor
import logging
import os

def setup_observability(service_name: str):
    """Setup OpenTelemetry instrumentation"""
    
    # Create resource with service information
    resource = Resource.create({
        "service.name": service_name,
        "service.version": "1.0.0",
        "deployment.environment": os.getenv("ENVIRONMENT", "development")
    })
    
    # Setup tracing
    trace_provider = TracerProvider(resource=resource)
    
    otlp_exporter = OTLPSpanExporter(
        endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317"),
        insecure=True
    )
    
    trace_provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
    trace.set_tracer_provider(trace_provider)
    
    # Setup metrics
    metric_reader = PeriodicExportingMetricReader(
        OTLPMetricExporter(
            endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317"),
            insecure=True
        ),
        export_interval_millis=30000
    )
    
    meter_provider = MeterProvider(resource=resource, metric_readers=[metric_reader])
    metrics.set_meter_provider(meter_provider)
    
    # Instrument libraries
    LoggingInstrumentor().instrument(set_logging_format=True)

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='{"time": "%(asctime)s", "level": "%(levelname)s", "service": "' + service_name + '", "message": "%(message)s"}'
    )
    
    logging.info(f"OpenTelemetry instrumentation configured for {service_name}")

def instrument_fastapi(app):
    """Instrument FastAPI application"""
    FastAPIInstrumentor.instrument_app(app)

def instrument_sqlalchemy(engine):
    """Instrument SQLAlchemy"""
    if not _HAS_SQLALCHEMY:
        logging.getLogger(__name__).warning("SQLAlchemyInstrumentor not available; skipping SQLAlchemy instrumentation")
        return
    SQLAlchemyInstrumentor().instrument(engine=engine)
