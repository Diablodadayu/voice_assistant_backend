from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
import sys
import uvicorn

# If the script is executed directly (python app/main.py), sys.path[0]
# will be the `app/` directory which prevents imports like
# `from app.routers import ...` from finding the top-level package.
# Add the project root to sys.path so absolute imports work in both
# direct script execution and module execution (python -m app.main).
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app.routers import speech_routes, login_routes

app = FastAPI()


# -----------------------------
# Allow frontend (React) access
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # need be restricted later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(speech_routes.router)
app.include_router(login_routes.router)


# -----------------------------
# Root Endpoint
# -----------------------------
@app.get("/")
def root():
    return {"message": "Vosk Speech Recognition API is running!"}

if __name__ == "__main__":
    # Use the module path so uvicorn can locate the app when run from
    # the project root (eg. `python -m app.main` or `uvicorn app.main:app`).
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
