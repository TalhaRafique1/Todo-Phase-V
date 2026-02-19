"""OpenTelemetry tracing configuration for distributed tracing."""

import os
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource


def setup_tracing(service_name: str = "todo-backend") -> None:
    """Setup OpenTelemetry tracing.
    
    Args:
        service_name: Service name for tracing
    """
    # Check if tracing is enabled
    if os.getenv("ENABLE_TRACING", "false").lower() != "true":
        return
    
    # Create resource with service information
    resource = Resource.create({
        "service.name": service_name,
        "service.version": "2.0.0"
    })
    
    # Create tracer provider
    tracer_provider = TracerProvider(resource=resource)
    
    # Add OTLP exporter if Jaeger/Zipkin is available
    otlp_endpoint = os.getenv("OTLP_ENDPOINT", "http://localhost:4317")
    
    try:
        exporter = OTLPSpanExporter(endpoint=otlp_endpoint)
        processor = BatchSpanProcessor(exporter)
        tracer_provider.add_span_processor(processor)
        print(f"Tracing enabled with endpoint: {otlp_endpoint}")
    except Exception as e:
        print(f"Failed to setup tracing exporter: {e}")
    
    # Set global tracer provider
    trace.set_tracer_provider(tracer_provider)


def get_tracer(name: str) -> trace.Tracer:
    """Get tracer instance.
    
    Args:
        name: Tracer name
        
    Returns:
        Tracer instance
    """
    return trace.get_tracer(name)
