from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.edgar_service import fetch_rolling_form_d

router = APIRouter()

class PipelineRequest(BaseModel):
    start_date: str
    end_date: str
    row_limit: int

@router.post("/ingest")
def run_pipeline(req: PipelineRequest):
    try:
        # DATA EXPANSION BEFORE ANALYSIS: Auto-expand row limit to build a wide net
        expanded_limit = max(req.row_limit, 100)
        
        results = fetch_rolling_form_d(
            start_date=req.start_date,
            end_date=req.end_date,
            row_limit=expanded_limit
        )
        
        # Temporary mock AI & Web agent enrichment placeholder
        for idx, item in enumerate(results):
            # Feature 1: Sub-Vertical & Infra Score
            cats = [
                "Payments Infrastructure", "Banking-as-a-Service (BaaS)", 
                "Compliance (KYC/AML)", "Lending / Credit", 
                "Trading / Market Infrastructure", "Crypto Infrastructure", 
                "Ledger / Accounting Infrastructure", "Other Finance"
            ]
            cat = cats[idx % len(cats)]
            item['fintech_category'] = cat
            
            # Infra score logic mock
            if cat == "Other Finance" or cat == "Lending / Credit":
                item['infra_score'] = 15 + (idx % 15) # 15-30
            elif cat in ["Compliance (KYC/AML)", "Trading / Market Infrastructure"]:
                item['infra_score'] = 45 + (idx % 20) # 45-65
            else:
                item['infra_score'] = 80 + (idx % 20) # 80-100
            
            # Feature 3: Convergence & Headcount
            item['has_sec_signal'] = True
            item['has_external'] = True if idx % 3 == 0 else False
            item['headcount_momentum_pct'] = (idx * 7) % 30
            item['headcount_momentum'] = f"+{item['headcount_momentum_pct']}%"
            
            # Feature 2: Sparkline
            base_spark = [10, 15, 12, 18, 25, 20, 30]
            item['sparkline_data'] = [x + (idx*2) for x in base_spark]
            
            # Web Agent
            item['agent_summary'] = f"Found external activity for {item['company_name']}."
            item['source_links'] = [f"https://news.google.com/search?q={item['company_name']}"]

        return {"status": "success", "count": len(results), "data": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
