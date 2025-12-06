from fastapi import APIRouter, Body, Depends, Request
from fastapi.responses import JSONResponse
from morph_api.core.builders.schema_builder import SchemaBuilder
from morph_api.core.processor import RequestProcessor
from morph_api.core.security import SecurityManager # Assuming this exists from previous steps
from morph_api.core.cache import cache_manager

class RouterFactory:
    def __init__(self, security_config: dict):
        self.router = APIRouter()
        self.security_manager = SecurityManager(security_config)
        self.schema_builder = SchemaBuilder()  # Pattern: Composition

    def create_routes(self, config: dict):
        endpoints = config.get("endpoints", [])
        for endpoint in endpoints:
            self._register_single_endpoint(endpoint)
        return self.router

    def _register_single_endpoint(self, config: dict):
        # 1. Extract Basic Info
        path = config["path"]
        name = config["name"]
        method = config["method"]
        
        # 2. Build Models (Delegated to Builder)
        PathModel, QueryModel, BodyModel = self.schema_builder.build_validators(name, config)
        
        ResponseModel = self.schema_builder.build_response_model(name, config)

        # 3. Create the Processor (Delegated to Command)
        processor = RequestProcessor(
            action_type=config["action"],
            payload=config["payload"],
            path_model=PathModel,
            query_model=QueryModel,
            response_model=ResponseModel
        )
        
        # Extract Cache Config
        cache_config = config.get("cache", {})
        is_cache_enabled = cache_config.get("enabled", False)
        ttl = cache_config.get("ttl", 60) # Default 60 seconds

        # 4. Define The Handler Signature
        # We still need this wrapper to define the Body type hint for FastAPI to see
        async def endpoint_handler(
            request: Request,
            body_data: BodyModel = Body(...) if BodyModel else None
        ):
            # Convert Pydantic Body to Dict before passing to processor
            body_dict = body_data.model_dump(mode='json') if body_data else {}
            
            request_params = {**request.path_params, **dict(request.query_params)}
            
            # --- CACHE HIT CHECK ---
            if is_cache_enabled and request.method == "GET":
                cached_result = await cache_manager.get(config["name"], request_params)
                if cached_result:
                    # Add a header so developer knows it came from cache
                    return JSONResponse(
                        content={"success": True, "data": cached_result, "source": "cache"}
                    )
            
            result_response = await processor.process(request, body_dict)
            real_data = result_response.get("data")
            # --- CACHE MISS: SAVE IT ---
            if is_cache_enabled and request.method == "GET":
                await cache_manager.set(config["name"], request_params, real_data, ttl)

            return result_response

        # 5. Security Injection
        deps = []
        if self.security_manager.is_protected(path, config.get("auth")):
            deps.append(Depends(self.security_manager.verify_token))

        # 6. Register Route
        self.router.add_api_route(
            path=path,
            endpoint=endpoint_handler,
            methods=[method],
            name=name,
            dependencies=deps
        )