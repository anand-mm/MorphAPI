import time
import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from morph_api.utils.logger import app_logger, request_id_ctx

class RequestLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # 1. Generate Unique Correlation ID
        request_id = str(uuid.uuid4())[:8] # Shorten for readability if desired
        
        # 2. Set it in Context (Global for this request)
        token = request_id_ctx.set(request_id)
        
        start_time = time.time()
        
        # 3. Log Entry
        app_logger.info(f"➡️ Incoming Request: {request.method} {request.url.path}")

        try:
            # 4. Process Request
            response = await call_next(request)
            
            # 5. Log Success
            process_time = (time.time() - start_time) * 1000
            app_logger.info(
                f"⬅️ Response: {response.status_code} | Took: {process_time:.2f}ms"
            )
            
            # Inject ID into Response Headers (for Frontend debugging)
            response.headers["X-Request-ID"] = request_id
            return response
            
        except Exception as e:
            # 6. Log Unhandled Errors with Traceback
            app_logger.exception(f"❌ Unhandled Exception: {str(e)}")
            raise e
            
        finally:
            # Clean up context
            request_id_ctx.reset(token)