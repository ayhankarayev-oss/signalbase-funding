from fastapi import APIRouter, HTTPException
from typing import Dict, Any, Optional
from pydantic import BaseModel
import httpx
from services.signalbase_client import fetch_signalbase_data

router = APIRouter()

class SignalBaseQuery(BaseModel):
    limit: Optional[int] = 10
    search: Optional[str] = ""
    countries: Optional[str] = ""
    subcategories: Optional[str] = ""
    date_preset: Optional[str] = ""
    round: Optional[str] = ""
    currency: Optional[str] = ""
    sub_tab: Optional[str] = "funding"

@router.post("/run")
async def run_signalbase_pipeline(query: SignalBaseQuery):
    try:
        # Pass payload matrix upstream for native sanitization
        filters = query.dict()
        limit = filters.pop("limit", 10)
        sub_tab = filters.pop("sub_tab", "funding")
        
        # Dispatch to generalized intelligence engine
        result = await fetch_signalbase_data(sub_tab=sub_tab, filters=filters, limit=limit)
        
        if not result.get("success"):
            raise HTTPException(status_code=500, detail=result.get("error", "Unknown pipeline error"))
            
        return result
        
    except httpx.HTTPError as he:
         raise HTTPException(status_code=502, detail=f"Bad Gateway: External network failure ({str(he)})")
    except Exception as e:
        print(f"[ERROR] SignalBase Route Failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
