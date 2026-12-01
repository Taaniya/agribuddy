import logging
import traceback
from typing import Optional, Any
from functools import wraps

# Global tracer singleton
_tracer: Optional[Any] = None


class NoOpTracer:
    """No-op tracer for when Phoenix is not available."""
    
    def llm(self, name: str):
        """Decorator that does nothing."""
        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                return await func(*args, **kwargs)
            return wrapper
        return decorator
    
    def start_as_current_span(self, name: str, **kwargs):
        """Context manager that does nothing."""
        class NoOpSpan:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                pass
        return NoOpSpan()


def initialize_tracer() -> Any:
    global _tracer
    try:
        from phoenix.otel import register
        tracer_provider = register(project_name="ArgiBuddy",
                                   batch=True,     # Set to True for production to avoid latency & performance overhead
                                   auto_instrument=True
                                   )
        tracer = tracer_provider.get_tracer(__name__)
        return tracer

    except Exception as exc:
        logging.error(traceback.format_exc())
        logging.info("Failed to import phoenix tracer. Using no-op tracer. Ensure that phoenix is installed for tracing.")
        return NoOpTracer()


