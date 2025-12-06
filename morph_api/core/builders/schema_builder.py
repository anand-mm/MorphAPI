from morph_api.core.model_builder import create_dynamic_model
from typing import Dict, Tuple, Optional, Type
from pydantic import BaseModel

class SchemaBuilder:
    """
    Pattern: Builder / Helper
    Responsibility: Parses raw YAML config and constructs the necessary Pydantic Models.
    """
    
    def build_validators(self, endpoint_name: str, config: Dict) -> Tuple[Optional[Type[BaseModel]], Optional[Type[BaseModel]], Optional[Type[BaseModel]]]:
        # 1. Extract and Split Parameters
        raw_params = config.get("params", {})
        path_schema = {}
        query_schema = {}

        for param_name, rules in raw_params.items():
            if isinstance(rules, str): 
                rules = {"type": rules}

            # 'in' keyword logic
            location = rules.get("in", "query") 
            
            # Clean copy without 'in' key for Pydantic
            clean_rules = rules.copy()
            clean_rules.pop("in", None)

            if location == "path":
                rules["required"] = True  # Path params are always required
                path_schema[param_name] = clean_rules
            elif location == "query":
                query_schema[param_name] = clean_rules

        # 2. Build Models using the low-level model_builder
        PathModel = create_dynamic_model(f"{endpoint_name}Path", path_schema)
        QueryModel = create_dynamic_model(f"{endpoint_name}Query", query_schema)
        BodyModel = create_dynamic_model(f"{endpoint_name}Body", config.get("body_schema", {}))

        return PathModel, QueryModel, BodyModel
    
    def build_response_model(self, endpoint_name: str, config: dict) -> Optional[Type[BaseModel]]:
        """
        Creates a Pydantic model used to filter the output data.
        """
        response_schema = config.get("response_schema")
        if not response_schema:
            return None
            
        # We reuse the logic from create_dynamic_model
        # But we name it distinctively so it doesn't conflict with input models
        return create_dynamic_model(f"{endpoint_name}Response", response_schema)