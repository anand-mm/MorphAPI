import os
import glob
import yaml
import re
from typing import Dict, Any
from dotenv import load_dotenv

# 1. Load Environment Variables from .env
load_dotenv()

class ConfigLoader:
    def __init__(self, config_dir: str):
        self.config_dir = config_dir
        self.config_data = {"endpoints": []} # Master config bucket
        
        implementation_dir = os.path.dirname(config_dir)
        env_path = os.path.join(implementation_dir, ".env")

        print(f"🔐 Loading secrets from: {env_path}") # Debug print

        # 2. Explicitly load that specific file
        # 'override=True' ensures .env overwrites any system env vars (optional but recommended)
        if os.path.exists(env_path):
            load_dotenv(dotenv_path=env_path, override=True)
        else:
            print(f"⚠️ Warning: No .env file found at {env_path}")

    def load(self) -> Dict[str, Any]:
        """
        Loads all YAMLs, merges them, and substitutes Env Vars.
        """
        # A. Load Settings
        self._merge_file(os.path.join(self.config_dir, "settings.yaml"))

        # B. Load Security
        self._merge_file(os.path.join(self.config_dir, "security.yaml"))

        # C. Load All Routes (loops through config/routes/*.yaml)
        routes_pattern = os.path.join(self.config_dir, "routes", "*.yaml")
        for route_file in glob.glob(routes_pattern):
            self._merge_file(route_file)

        return self.config_data

    def _merge_file(self, filepath: str):
        if not os.path.exists(filepath):
            return

        with open(filepath, "r") as f:
            # Read file content as string first
            content = f.read()
            
            # Substitute ${VAR} with os.environ values
            content = self._substitute_env_vars(content)
            
            # Parse YAML
            data = yaml.safe_load(content)
            if not data:
                return

            # Merge logic
            if "endpoints" in data:
                self.config_data["endpoints"].extend(data["endpoints"])
            else:
                # Merge top-level keys (security, database_url, etc.)
                self.config_data.update(data)

    def _substitute_env_vars(self, content: str) -> str:
        """
        Replaces ${VAR_NAME} with actual environment value.
        Throws error if VAR is missing.
        """
        pattern = re.compile(r'\$\{(\w+)\}')
        
        def replace(match):
            var_name = match.group(1)
            val = os.getenv(var_name)
            if val is None:
                raise ValueError(f"❌ Missing Environment Variable in .env: {var_name}")
            return val
            
        return pattern.sub(replace, content)