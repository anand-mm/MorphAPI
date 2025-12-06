import sys
from loguru import logger
from contextvars import ContextVar

# Context Var to hold the Request ID
request_id_ctx: ContextVar[str] = ContextVar("request_id", default="-")

def get_request_id():
    return request_id_ctx.get()

# Filter to inject Request ID into every log record
def request_id_filter(record):
    record["extra"]["request_id"] = get_request_id()
    return True

def setup_logging():
    """
    Configures logging:
    1. Console -> Human Readable (Text)
    2. File    -> Machine Readable (JSON)
    """
    # Remove default handlers to prevent duplicate logs
    logger.remove()

    # --- SINK 1: CONSOLE (For You - The Developer) ---
    # We set serialize=False so you don't get the big JSON block
    logger.add(
        sys.stderr,
        format=(
            "<green>{time:HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{extra[request_id]}</cyan> | "
            "<level>{message}</level>"
        ),
        level="DEBUG",
        filter=request_id_filter,
        colorize=True,
        serialize=False # <--- THIS IS THE KEY FIX
    )

    # --- SINK 2: FILE (For The System - Future Audit) ---
    # We keep serialize=True here so production tools can read it
    logger.add(
        "logs/app.json",
        rotation="10 MB",
        retention="10 days",
        level="INFO",
        filter=request_id_filter,
        serialize=True  # JSON Format
    )
    
    return logger

# Initialize
app_logger = setup_logging()