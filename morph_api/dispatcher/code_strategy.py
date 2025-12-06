import importlib
import inspect
from morph_api.dispatcher.handler import ActionStrategy
from morph_api.core.db import db_manager
from typing import Any, Dict

class CustomCodeStrategy(ActionStrategy):
    async def execute(self, payload: str, params: Dict[str, Any], body: Dict[str, Any] = None) -> Any:
        """
        Payload format: "module_path.function_name"
        Example: "actions.order_logic.process_refund"
        """
        try:
            # 1. Parse the path (e.g., actions.order_logic -> process_refund)
            module_path, func_name = payload.rsplit('.', 1)
            
            # 2. Dynamically Import the Module
            # The 'implementation' folder must be in sys.path for this to work
            module = importlib.import_module(module_path)
            
            # 3. Get the Function
            func = getattr(module, func_name)
            
            # 4. Inspect Function Signature to inject dependencies
            # This is "Dependency Injection" - we only pass what the function asks for
            sig = inspect.signature(func)
            kwargs = {}
            
            if "params" in sig.parameters:
                kwargs["params"] = params
            if "body" in sig.parameters:
                kwargs["body"] = body
            if "db" in sig.parameters:
                # We give them a session so they can run DB queries!
                async with db_manager.get_session() as session:
                    kwargs["db"] = session
                    # 5. Execute (Await if async)
                    if inspect.iscoroutinefunction(func):
                        return await func(**kwargs)
                    else:
                        return func(**kwargs)

        except ImportError as e:
            raise ValueError(f"Could not find module: {payload}. Error: {e}")
        except AttributeError:
            raise ValueError(f"Could not find function in module: {payload}")
        except Exception as e:
            raise RuntimeError(f"Error in custom logic: {str(e)}")