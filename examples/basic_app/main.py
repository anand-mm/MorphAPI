import os
import uvicorn
from morph_api import MorphApp

# Point to the config FOLDER
# In this example, the 'config' folder is in the same directory as this script.
config_folder = os.path.join(os.path.dirname(__file__), "config")

# 1. Initialize the Framework with your config
app_instance = MorphApp(config_dir=config_folder)

# 2. Expose the inner FastAPI object (Required for WSGI/Testing)
app = app_instance.app

# 3. Run the server
if __name__ == "__main__":
    # Use uvicorn directly for better control, or app_instance.run() if it wraps uvicorn
    # For now, let's keep it simple and use the method provided by the framework if it exists,
    # or uvicorn directly.
    # app_instance.run() equivalent:
    uvicorn.run(app, host="127.0.0.1", port=8000)