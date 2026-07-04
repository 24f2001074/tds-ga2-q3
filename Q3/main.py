from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import dotenv_values
import os

app = FastAPI()

# Allow browser requests from anywhere
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- DEFAULTS ----------------
config = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000",
}

# ---------------- YAML LAYER ----------------
config["debug"] = True

# ---------------- .env LAYER ----------------
env_file = dotenv_values(".env")

if "NUM_WORKERS" in env_file:
    config["workers"] = int(env_file["NUM_WORKERS"])

if "APP_API_KEY" in env_file:
    config["api_key"] = env_file["APP_API_KEY"]

# ---------------- OS ENV LAYER ----------------
if "APP_WORKERS" in os.environ:
    config["workers"] = int(os.environ["APP_WORKERS"])

if "APP_DEBUG" in os.environ:
    config["debug"] = os.environ["APP_DEBUG"].lower() in (
        "true",
        "1",
        "yes",
        "on",
    )

if "APP_API_KEY" in os.environ:
    config["api_key"] = os.environ["APP_API_KEY"]


def convert(value):
    if isinstance(value, str):
        if value.lower() in ("true", "1", "yes", "on"):
            return True
        if value.lower() in ("false", "0", "no", "off"):
            return False
        if value.isdigit():
            return int(value)
    return value


@app.get("/effective-config")
async def effective_config(set: list[str] = Query(default=[])):
    cfg = config.copy()

    for item in set:
        if "=" not in item:
            continue

        key, value = item.split("=", 1)
        cfg[key] = convert(value)

    cfg["api_key"] = "****"

    return cfg
