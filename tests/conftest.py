from src.utils.logging_config import setup_logging


def pytest_configure():
    """Configure logging for pytest to capture all log messages."""
    setup_logging()
