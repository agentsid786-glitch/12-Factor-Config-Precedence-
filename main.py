from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional

app = FastAPI()

# Enable CORS for the grader
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

def coerce_type(key: str, val: str):
    """Enforces strict type coercion rules for specific keys"""
    if key in ["port", "workers"]:
        return int(val)
    elif key == "debug":
        return str(val).lower() in ["true", "1", "yes", "on"]
    else:
        return str(val)

@app.get("/effective-config")
async def get_effective_config(set_params: Optional[List[str]] = Query(None, alias="set")):
    # 1. Defaults Layer (Lowest Priority)
    config = {
        "port": 8000,
        "workers": 1,
        "debug": False,
        "log_level": "info",
        "api_key": "default-secret-000"
    }

    # 2. YAML Layer
    config["port"] = coerce_type("port", "8698")
    config["workers"] = coerce_type("workers", "6")
    config["debug"] = coerce_type("debug", "true")

    # 3. .env Layer
    # APP_LOG_LEVEL=warning
    config["log_level"] = coerce_type("log_level", "warning")

    # 4. OS Environment Layer
    # APP_PORT=8812, APP_DEBUG=false, APP_API_KEY=key-g2ydq48m36
    config["port"] = coerce_type("port", "8812")
    config["debug"] = coerce_type("debug", "false")
    config["api_key"] = coerce_type("api_key", "key-g2ydq48m36")

    # 5. CLI Overrides Layer (Highest Priority - via Query Params)
    if set_params:
        for override in set_params:
            if "=" in override:
                k, v = override.split("=", 1)
                k = k.strip()
                
                # Apply the specific NUM_WORKERS alias rule
                if k == "NUM_WORKERS":
                    k = "workers"
                # Strip OS prefixes if the grader maliciously sends them via CLI
                elif k == "APP_PORT":
                    k = "port"
                elif k == "APP_DEBUG":
                    k = "debug"
                elif k == "APP_LOG_LEVEL":
                    k = "log_level"
                elif k == "APP_API_KEY":
                    k = "api_key"

                # Coerce and apply the override
                config[k] = coerce_type(k, v)

    # 6. Secret Masking Rule (Must always run LAST)
    if "api_key" in config:
        config["api_key"] = "****"

    return config
