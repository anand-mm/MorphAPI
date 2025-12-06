import pytest
import os
from morph_api.core.config_loader import ConfigLoader

def test_config_loader_env_substitution(tmp_path):
    # 1. Create a dummy config file with env var
    config_file = tmp_path / "test_config.yaml"
    config_file.write_text('database_url: "${TEST_DB_URL}"')
    
    # 2. Set Env Var
    os.environ["TEST_DB_URL"] = "postgres://test:test@localhost/testdb"
    
    # 3. Load
    loader = ConfigLoader(str(tmp_path))
    # Mock _merge_file to read our temp file
    loader._merge_file(str(config_file))
    
    # 4. Assert
    assert loader.config_data["database_url"] == "postgres://test:test@localhost/testdb"

def test_config_loader_missing_env_var(tmp_path):
    config_file = tmp_path / "bad_config.yaml"
    config_file.write_text('secret: "${MISSING_VAR}"')
    
    loader = ConfigLoader(str(tmp_path))
    
    # Should raise ValueError
    with pytest.raises(ValueError, match="Missing Environment Variable"):
        loader._merge_file(str(config_file))
