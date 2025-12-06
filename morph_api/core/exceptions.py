from fastapi import Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, NoResultFound, SQLAlchemyError
from jose import JWTError
from pydantic import ValidationError
from morph_api.utils.logger import app_logger, get_request_id

# 1. Standard Error Response Structure
def create_error_response(status_code: int, message: str, error_code: str):
    """
    Standard JSON format for all API errors.
    """
    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "error": {
                "code": error_code,
                "message": message,
                "request_id": get_request_id() # Traceability!
            }
        }
    )

# 2. Handler Functions

async def database_integrity_handler(request: Request, exc: IntegrityError):
    """
    Handles Unique Constraints (e.g. Duplicate Email)
    """
    # Parse the rough SQL error message to be more friendly
    # exc.orig is the raw driver error
    detail = str(exc.orig) if exc.orig else "Database Integrity Error"
    
    app_logger.warning(f"⚠️ Integrity Error: {detail}")
    
    return create_error_response(
        status_code=status.HTTP_409_CONFLICT,
        message="Resource already exists or constraint violation occurred.",
        error_code="CONFLICT"
    )

async def not_found_handler(request: Request, exc: NoResultFound):
    app_logger.info(f"🔍 Resource not found")
    return create_error_response(
        status_code=status.HTTP_404_NOT_FOUND,
        message="Requested resource was not found.",
        error_code="NOT_FOUND"
    )

async def validation_handler(request: Request, exc: ValueError):
    """
    Handles custom ValueError raised from strategies
    """
    app_logger.warning(f"⚠️ Validation Error: {str(exc)}")
    return create_error_response(
        status_code=status.HTTP_400_BAD_REQUEST,
        message=str(exc),
        error_code="BAD_REQUEST"
    )

async def database_error_handler(request: Request, exc: SQLAlchemyError):
    """
    Handles generic DB errors (connection lost, syntax error, etc.)
    """
    app_logger.error(f"❌ Database Error: {str(exc)}")
    return create_error_response(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        message="Database service unavailable or query failed.",
        error_code="DB_ERROR"
    )

async def pydantic_validation_handler(request: Request, exc: ValidationError):
    """
    Handles Pydantic Validation Errors (bubbled up from processor)
    """
    errors = [f"{err['loc'][-1]}: {err['msg']}" for err in exc.errors()]
    app_logger.warning(f"⚠️ Validation Error: {errors}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Input validation failed.",
                "details": errors,
                "request_id": get_request_id()
            }
        }
    )

async def global_exception_handler(request: Request, exc: Exception):
    """
    Catch-all for unexpected bugs (500).
    """
    # Log the full traceback for the developer
    app_logger.exception(f"❌ Unhandled Server Error: {str(exc)}")
    
    return create_error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="An unexpected internal error occurred.",
        error_code="INTERNAL_ERROR"
    )

def register_exception_handlers(app):
    """
    Wiring function to attach handlers to FastAPI app.
    """
    app.add_exception_handler(IntegrityError, database_integrity_handler)
    app.add_exception_handler(NoResultFound, not_found_handler)
    app.add_exception_handler(ValueError, validation_handler)
    app.add_exception_handler(JWTError, validation_handler) # Map JWT to 400 or 401
    app.add_exception_handler(SQLAlchemyError, database_error_handler) # NEW
    app.add_exception_handler(ValidationError, pydantic_validation_handler) # NEW
    app.add_exception_handler(Exception, global_exception_handler)