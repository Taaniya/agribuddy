"""
File watcher for document ingestion using watchdog.

Monitors the handbooks directory for file changes and triggers Celery
ingestion tasks when new or updated documents are detected.
"""

import time
import logging
import traceback
from pathlib import Path

from watchdog.events import FileSystemEventHandler, FileCreatedEvent, FileModifiedEvent
from watchdog.observers import Observer

from src.config import settings
from src.ingestion.tasks import run_ingestion_task

logger = logging.getLogger(__name__)


class DocumentEventHandler(FileSystemEventHandler):
    """Handles file system events for document changes."""

    def __init__(self, debounce_seconds: int = 5):
        """Initialize the event handler with debouncing.

        Args:
            debounce_seconds: Minimum time between task triggers to avoid
                duplicate processing of rapid file changes.
        """
        super().__init__()
        self.debounce_seconds = debounce_seconds
        self.last_trigger_time = 0

    def on_created(self, event: FileCreatedEvent) -> None:
        """Handle file creation events."""
        if event.is_directory:
            return
        self._handle_file_event(event.src_path, "created")

    def on_modified(self, event: FileModifiedEvent) -> None:
        """Handle file modification events."""
        if event.is_directory:
            return
        self._handle_file_event(event.src_path, "modified")

    def _handle_file_event(self, file_path: str, event_type: str) -> None:
        """Process a file event with debouncing.

        Args:
            file_path: Path to the file that triggered the event.
            event_type: Type of event (created/modified).
        """
        current_time = time.time()
        time_since_last_trigger = current_time - self.last_trigger_time

        # Debounce to avoid rapid successive triggers
        if time_since_last_trigger < self.debounce_seconds:
            logger.debug(
                f"Debouncing {event_type} event for {file_path} "
                f"(last trigger {time_since_last_trigger:.1f}s ago)"
            )
            return

        # Only process PDF or .docx files
        if not (file_path.lower().endswith(".pdf") or file_path.lower().endswith(".docx")):
            logger.debug(f"Skipping non-PDF/.docx file: {file_path}")
            return

        logger.info(f"File {event_type}: {file_path}")
        self.last_trigger_time = current_time

        # Trigger Celery task asynchronously
        try:
            run_ingestion_task.delay(file_path=file_path)
            logger.info(f"Celery ingestion task dispatched for {file_path}")
        except Exception as e:
            logger.error(f"Failed to dispatch Celery task for {file_path}: {e} \n Error trace: {traceback.print_exc()}")


class DocumentWatcher:
    """Watches the handbooks directory for document changes."""

    def __init__(self, watch_path: Path = None, debounce_seconds: int = 5):
        """Initialize the document watcher.

        Args:
            watch_path: Directory to watch. Defaults to settings.input_dir.
            debounce_seconds: Minimum time between task triggers.
        """
        self.watch_path = Path(watch_path) if watch_path else settings.input_dir
        self.debounce_seconds = debounce_seconds
        self.observer = Observer()
        self.event_handler = DocumentEventHandler(debounce_seconds=debounce_seconds)

    def start(self) -> None:
        """Start watching the directory."""
        if not self.watch_path.exists():
            logger.warning(f"Watch path does not exist: {self.watch_path}")
            self.watch_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created watch directory: {self.watch_path}")

        logger.info(f"Starting file watcher on: {self.watch_path}")
        self.observer.schedule(
            self.event_handler,
            str(self.watch_path),
            recursive=True,
        )
        self.observer.start()
        logger.info("File watcher started successfully")

    def stop(self) -> None:
        """Stop watching the directory."""
        logger.info("Stopping file watcher...")
        self.observer.stop()
        self.observer.join()
        logger.info("File watcher stopped")

    def run_forever(self) -> None:
        """Run the watcher indefinitely until interrupted.

        This is a blocking call that keeps the watcher running.
        Use Ctrl+C to stop.
        """
        try:
            self.start()
            logger.info("Watcher is running. Press Ctrl+C to stop.")
            while self.observer.is_alive():
                self.observer.join(timeout=1)
        except KeyboardInterrupt:
            logger.info("Received interrupt signal")
        finally:
            self.stop()


if __name__ == "__main__":
    # Configure basic logging for standalone execution
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    watcher = DocumentWatcher()
    watcher.run_forever()
