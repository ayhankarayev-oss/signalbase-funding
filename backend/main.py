import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, List, Dict
import datetime

# Import refactored EDGAR service
from services.edgar_service import fetch_rolling_form_d

app = FastAPI(
    title="Mercato Intelligence Terminal API",
    version="1.0.0"
)

from core.config import settings
import sys
from api.router import api_router

@app.on_event("startup")
async def startup_event():
    print("MERCATO TERMINAL STARTED - Core APIs Loaded")

app.include_router(api_router, prefix="/api")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for MVP response delivery
app.state.latest_filings = []
app.state.signalbase_cache = []

@app.get("/api/filings")
def get_filings():
    return app.state.latest_filings

@app.get("/api/health")
def health_check():
    return {"status": "ok"}

# Verify we serve the CDN React frontend
frontend_dir = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'static')
app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

@app.get("/")
def read_root():
    return FileResponse(f"{frontend_dir}/index.html")
