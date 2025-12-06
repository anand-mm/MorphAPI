# morph_api/tools/scaffold.py
import yaml
from sqlalchemy import create_engine, inspect

# Map SQL Types to your Framework's YAML Types
TYPE_MAP = {
    "INTEGER": "int",
    "VARCHAR": "str",
    "TEXT": "str",
    "BOOLEAN": "bool",
    "FLOAT": "float",
    "TIMESTAMP": "str", # Simplification for JSON
    "DATE": "str"
}

def generate_config_from_db(db_url: str, output_file="generated_api.yaml"):
    print(f"🔍 Connecting to {db_url}...")
    
    # Convert async driver to sync driver for scaffolding
    sync_db_url = db_url.replace("+asyncpg", "").replace("postgresql://", "postgresql+psycopg2://")
    print(f"🔄 Using sync URL: {sync_db_url}")
    
    # We use a sync engine here just for the one-time scaffolding script
    engine = create_engine(sync_db_url)
    inspector = inspect(engine)
    
    endpoints = []
    
    # Get all table names
    tables = inspector.get_table_names()
    print(f"📦 Found {len(tables)} tables. Generating YAML...")

    for table in tables:
        columns = inspector.get_columns(table)
        
        # 1. Generate the 'GET' endpoint
        endpoints.append({
            "name": f"list_{table}",
            "path": f"/{table}",
            "method": "GET",
            "description": f"Fetch data from {table}",
            "action": "database_query",
            "payload": f"SELECT * FROM {table} LIMIT 100"
        })
        
        # 2. Generate the 'POST' endpoint
        # Extract column names for the INSERT statement
        col_names = [c['name'] for c in columns if c['name'] != 'id'] # Skip ID (assuming auto-increment)
        col_types = {
            c['name']: TYPE_MAP.get(str(c['type']).split('(')[0], "str") 
            for c in columns if c['name'] != 'id'
        }
        
        param_placeholders = ", ".join([f":{name}" for name in col_names])
        col_list = ", ".join(col_names)

        endpoints.append({
            "name": f"create_{table}",
            "path": f"/{table}",
            "method": "POST",
            "description": f"Insert into {table}",
            "action": "database_query",
            "payload": f"INSERT INTO {table} ({col_list}) VALUES ({param_placeholders})",
            "body_schema": col_types
        })

    # Save to file
    full_config = {"database_url": db_url, "endpoints": endpoints}
    
    with open(output_file, "w") as f:
        yaml.dump(full_config, f, sort_keys=False)
        
    print(f"✅ Generated configuration for {len(tables)} tables in '{output_file}'")

if __name__ == "__main__":
    # Usage: python morph_api/tools/scaffold.py
    # In real usage, get this URL from an argument
    # Use sync driver (psycopg2) for scaffolding, not async (asyncpg)
    TEST_DB = "postgresql+psycopg2://user:password@localhost/mydb"
    generate_config_from_db(TEST_DB)