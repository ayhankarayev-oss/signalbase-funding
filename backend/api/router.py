from fastapi import APIRouter
from .endpoints import companies, signals, edgar

api_router = APIRouter()
api_router.include_router(edgar.router, prefix="/edgar", tags=["edgar"])
api_router.include_router(companies.router, prefix="/companies", tags=["companies"])
