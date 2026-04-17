from fastapi import APIRouter
from .endpoints import companies, signals, edgar, signalbase

api_router = APIRouter()
api_router.include_router(edgar.router, prefix="/edgar", tags=["edgar"])
api_router.include_router(companies.router, prefix="/companies", tags=["companies"])
api_router.include_router(signalbase.router, prefix="/signalbase", tags=["signalbase"])
