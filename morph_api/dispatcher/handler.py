from abc import ABC, abstractmethod
from typing import Any, Dict

class ActionStrategy(ABC):
    """
    The Interface that all actions (SQL, HTTP, Code) must follow.
    """
    @abstractmethod
    async def execute(self, payload: str, params: Dict[str, Any], body: Dict[str, Any] = None) -> Any:
        pass