from contextlib import asynccontextmanager
from fastapi import FastAPI
from morph_api.core.router_factory import RouterFactory
from morph_api.core.db import db_manager
from morph_api.utils.logger import app_logger
import yaml
import string

from morph_api.core.config_loader import ConfigLoader
from morph_api.core.middleware import RequestLogMiddleware
from morph_api.core.exceptions import register_exception_handlers
from morph_api.core.cache import cache_manager  # NEW

class MorphApp:
    def __init__(self, config_dir: str):
        self.config_loader = ConfigLoader(config_dir)
        self.config = self.config_loader.load()
        
        app_logger.info("🔧 Initializing MorphAPI Application...")
        
        # Extract security section, default to empty dict if missing
        security_config = self.config.get("security", {})

        # Define Lifecycle (Startup/Shutdown)
        @asynccontextmanager
        async def lifespan(app: FastAPI):
            # --- Startup ---
            db_url = self.config.get("database_url")
            if db_url:
                db_manager.init_db(db_url)
                app_logger.info("✅ Database Initialized on Startup.")
                
            # 2. Start Cache (NEW)
            # Load REDIS_URL from Env or Config
            redis_url = self.config.get("redis_url")
            await cache_manager.init(redis_url)
            
            yield # App is running
            
            # --- Shutdown ---
            await db_manager.close_db()
            await cache_manager.close()

        self.app = FastAPI(title="MorphAPI", lifespan=lifespan)
        self.app.add_middleware(RequestLogMiddleware)
        register_exception_handlers(self.app)
        self.router_factory = RouterFactory(security_config)
        self._load_routes()
        app_logger.info("🔧 Routes Loaded Successfully.")

    def _load_routes(self):
        # Pass the already loaded config
        dynamic_router = self.router_factory.create_routes(self.config)
        self.app.include_router(dynamic_router, prefix="/api/v1")

    def run(self, host="0.0.0.0", port=8000, reload=False):
        import uvicorn
        # If reload is needed, user should run: uvicorn main:app --reload
        # from the command line with an import string
        uvicorn.run(self.app, host=host, port=port, reload=reload)