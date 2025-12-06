import pytest
from unittest.mock import MagicMock, AsyncMock
from morph_api.dispatcher.sql_strategy import SQLStrategy
from morph_api.core.db import db_manager

@pytest.mark.asyncio
async def test_sql_strategy_execute(mock_db_manager):
    # 1. Setup
    # We need to patch the global db_manager with our mock
    # Since we can't easily patch the imported module variable in this scope without patching where it's used
    # We will rely on the fact that we can patch 'morph_api.dispatcher.sql_strategy.db_manager'
    
    with pytest.MonkeyPatch.context() as m:
        m.setattr("morph_api.dispatcher.sql_strategy.db_manager", mock_db_manager)
        
        strategy = SQLStrategy()
        payload = "SELECT * FROM users WHERE id = :id"
        params = {"id": 1}
        
        # 2. Execute
        await strategy.execute(payload, params)
        
        # 3. Verify
        # Get the session mock from the manager mock
        session = mock_db_manager.get_session.return_value.__aenter__.return_value
        
        # Verify execute was called
        assert session.execute.called
        
        # Verify arguments
        call_args = session.execute.call_args
        stmt = call_args[0][0] # The SQLAlchemy text() object
        binds = call_args[0][1]
        
        assert str(stmt) == payload
        assert binds["id"] == 1

@pytest.mark.asyncio
async def test_sql_strategy_injection_prevention(mock_db_manager):
    """
    Verifies that Jinja2 rendering does NOT include user input.
    """
    with pytest.MonkeyPatch.context() as m:
        m.setattr("morph_api.dispatcher.sql_strategy.db_manager", mock_db_manager)
        
        strategy = SQLStrategy()
        # Payload trying to use Jinja2 injection
        payload = "SELECT * FROM users WHERE name = '{{ injected }}'"
        params = {"injected": "BAD_ACTOR"}
        
        # Execute
        await strategy.execute(payload, params)
        
        # Verify
        session = mock_db_manager.get_session.return_value.__aenter__.return_value
        call_args = session.execute.call_args
        stmt = str(call_args[0][0])
        
        # CRITICAL ASSERTION:
        # The jinja2 tag {{ injected }} should be rendered as empty string because
        # we are NOT passing params to render().
        # If it was "BAD_ACTOR", injection succeeded (FAIL).
        assert "BAD_ACTOR" not in stmt
        assert "name = ''" in stmt or "name = ''" in stmt.replace("'", "'") # Check for empty render
