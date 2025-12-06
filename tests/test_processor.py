import pytest
from unittest.mock import MagicMock, AsyncMock
from fastapi import Request, HTTPException
from morph_api.core.processor import RequestProcessor
from morph_api.dispatcher.manager import dispatcher

@pytest.mark.asyncio
async def test_processor_success():
    # 1. Setup
    mock_strategy = AsyncMock()
    mock_strategy.execute.return_value = {"id": 1, "name": "Test"}
    
    # Mock dispatcher to return our strategy
    dispatcher.get_strategy = MagicMock(return_value=mock_strategy)
    
    processor = RequestProcessor(
        action_type="database_query",
        payload="SELECT 1",
        path_model=None,
        query_model=None
    )
    
    request = MagicMock(spec=Request)
    request.path_params = {}
    request.query_params = {}
    
    # 2. Execute
    result = await processor.process(request)
    
    # 3. Assert
    assert result["success"] is True
    assert result["data"]["id"] == 1
    mock_strategy.execute.assert_called_once()

@pytest.mark.asyncio
async def test_processor_propagates_exception():
    # 1. Setup Strategy that raises generic Exception
    mock_strategy = AsyncMock()
    mock_strategy.execute.side_effect = ValueError("Custom Error")
    
    dispatcher.get_strategy = MagicMock(return_value=mock_strategy)
    
    processor = RequestProcessor(
        action_type="database_query",
        payload="SELECT 1",
        path_model=None,
        query_model=None
    )
    
    request = MagicMock(spec=Request)
    request.path_params = {}
    request.query_params = {}

    # 2. Execute & Assert
    # It should NOT be caught by processor (no 500), but bubbled up
    with pytest.raises(ValueError, match="Custom Error"):
        await processor.process(request)
