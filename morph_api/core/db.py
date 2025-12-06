from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from morph_api.utils.logger import app_logger

class DatabaseManager:
    def __init__(self):
        self.engine = None
        self.session_factory = None

    def init_db(self, db_url: str):
        """
        Initializes the connection pool.
        """
        app_logger.info(f"🔌 Connecting to Database...")
        
        # 'echo=False' disables raw SQL printing (we handle logging ourselves)
        self.engine = create_async_engine(db_url, echo=False, future=True)
        
        self.session_factory = sessionmaker(
            self.engine, 
            expire_on_commit=False, 
            class_=AsyncSession
        )
        app_logger.success("✅ Database Connected Successfully.")

    async def close_db(self):
        if self.engine:
            await self.engine.dispose()
            app_logger.info("🛑 Database Disconnected.")

    def get_session(self) -> AsyncSession:
        """
        Returns a new session for a single request.
        """
        if not self.session_factory:
            raise RuntimeError("Database not initialized!")
        return self.session_factory()

# Singleton Instance
db_manager = DatabaseManager()