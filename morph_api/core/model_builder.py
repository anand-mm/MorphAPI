from pydantic import create_model, Field
from typing import Any, Dict, List, Optional, Type
import re

# Type Registry
TYPE_MAPPING = {
    "str": str,
    "int": int,
    "float": float,
    "bool": bool,
    "list": list,
    "dict": dict
}

def get_python_type(type_name: str) -> Type:
    return TYPE_MAPPING.get(type_name, str)

def create_dynamic_model(model_name: str, schema_config: dict):
    """
    Dynamically builds a Pydantic Model with validation rules.
    """
    if not schema_config:
        return None

    model_fields = {}

    for field_name, rules in schema_config.items():
        # Case 1: Simple definition (e.g., name: "str")
        if isinstance(rules, str):
            python_type = get_python_type(rules)
            # (Type, Default/Required) -> ... means required
            model_fields[field_name] = (python_type, ...)
        
        # Case 2: Advanced definition (e.g., age: {type: "int", gt: 18})
        elif isinstance(rules, dict):
            type_str = rules.get("type", "str")
            python_type = get_python_type(type_str)
            
            has_default = "default" in rules
            is_explicitly_required = rules.get("required", True) # Default to True
            
            # Extract validation parameters supported by Pydantic Field
            field_params = {}
            constraints = ["min_length", "max_length", "pattern", "gt", "ge", "lt", "le", "description"]
            for k in constraints:
              if k in rules: field_params[k] = rules[k]

            # Handling Required/Default
            if has_default:
                model_fields[field_name] = (python_type, Field(default=rules["default"], **field_params))
            elif not is_explicitly_required:
                model_fields[field_name] = (Optional[python_type], Field(default=None, **field_params))
            else:
                # If no default is provided, it is Required (...)
                model_fields[field_name] = (python_type, Field(..., **field_params))

    return create_model(model_name, **model_fields)