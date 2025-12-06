from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from morph_api.dispatcher.handler import ActionStrategy
from morph_api.core.db import db_manager
from morph_api.utils.logger import app_logger
from typing import Any, Dict
from jinja2 import Template

class SQLStrategy(ActionStrategy):
    async def execute(self, payload: str, params: Dict[str, Any], body: Dict[str, Any] = None) -> Any:
        """
        Executes raw SQL safely using the global DB manager.
        """
        # Merge path params and body data into one dictionary for binding
        bind_params = {**params, **(body or {})}
        
        template = Template(payload)
        # SECURITY FIX: Do not pass user input (bind_params) to Jinja2.
        # This prevents SQL injection via template manipulation.
        # All values must be bound using SQLAlchemy parameters (e.g. :value).
        rendered_sql = template.render()
        
        app_logger.debug(f"📝 Preparing SQL: {rendered_sql}")
        app_logger.debug(f"🔗 Bind Params: {bind_params}")

        async with db_manager.get_session() as session:
                # 1. Create the Safe Statement
                stmt = text(rendered_sql)
                
                # 2. Execute Query
                result = await session.execute(stmt, bind_params)
                
                # 3. Determine if it's a SELECT or INSERT/UPDATE
                if result.returns_rows:
                    # Fetch data (Convert rows to list of dicts)
                    keys = result.keys()
                    data = [dict(zip(keys, row)) for row in result.all()]
                    app_logger.info(f"✅ Query executed. Rows fetched: {len(data)}")
                    return data
                else:
                    # Commit changes (Insert/Update/Delete)
                    await session.commit()
                    app_logger.info("✅ Transaction Committed.")
                    return {"status": "success", "rows_affected": result.rowcount}