import traceback
from typing import Optional, Type
from fastapi import Request, HTTPException
from pydantic import BaseModel, TypeAdapter, ValidationError
from morph_api.dispatcher.manager import dispatcher
from morph_api.utils.logger import app_logger

class RequestProcessor:
    """
    Pattern: Command / Delegate
    Responsibility: Encapsulates the execution logic of a single request.
    """
    def __init__(self, action_type: str, payload: str, path_model, query_model, response_model: Optional[Type[BaseModel]] = None):
        self.action_type = action_type
        self.payload = payload
        self.path_model = path_model
        self.query_model = query_model
        self.response_model = response_model

    async def process(self, request: Request, body_data: dict = None):
        final_params = {}

        # 1. Validate Path Params
        if self.path_model:
            final_params.update(self.path_model(**request.path_params).model_dump())
        else:
            final_params.update(request.path_params)

        # 2. Validate Query Params
        if self.query_model:
            final_params.update(self.query_model(**dict(request.query_params)).model_dump())

        # 3. Merge Body Data
        if body_data:
            final_params.update(body_data)

        # 4. Dispatch to Strategy
        strategy = dispatcher.get_strategy(self.action_type)
        result = await strategy.execute(
            payload=self.payload,
            params=final_params,
            body=body_data
        )

        # 5. Apply Response Model if defined
        if self.response_model:
        # Case A: Result is a List (e.g., SELECT * FROM users)
          if isinstance(result, list):
            adapter = TypeAdapter(list[self.response_model])
            # validate_python filters fields that aren't in the model
            clean_data = adapter.validate_python(result)
            # model_dump converts it back to pure list of dicts
            return {"success": True, "data": [d.model_dump() for d in clean_data]}
        
        # Case B: Result is a Single Dict (e.g., SELECT ... LIMIT 1)
          elif isinstance(result, dict):
            clean_data = self.response_model.model_validate(result)
            return {"success": True, "data": clean_data.model_dump()}
            
            # If result is neither list nor dict, return as-is
        else:
            return {"success": True, "data": result}