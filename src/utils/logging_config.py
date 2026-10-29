import sys
import logging


def setup_logging(level: int = logging.INFO) -> None:
    """
    Configure structured logging for the entire application.
    
    This should be called once at application startup to ensure consistent
    logging across all modules.
    
    Args:
        level: The logging level (default: logging.INFO)
    """
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)]
    )
