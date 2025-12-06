import pytest
import os
import sys
from unittest.mock import MagicMock, AsyncMock

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

@pytest.fixture
def mock_db_session():
    """
    Fixture to mock SQLAlchemy Async Session
    """
    session = AsyncMock()
    result = MagicMock()
    result.returns_rows = True
    result.keys.return_value = ["id", "name"]
    result.all.return_value = [(1, "Test User")]
    session.execute.return_value = result
    return session

@pytest.fixture
def mock_db_manager(mock_db_session):
    """
    Fixture to mock the global db_manager
    """
    manager = MagicMock()
    # Mock context manager behavior
    ctx = AsyncMock()
    ctx.__aenter__.return_value = mock_db_session
    ctx.__aexit__.return_value = None
    manager.get_session.return_value = ctx
    return manager
