from edgar import set_identity, get_filings
from datetime import datetime, timedelta
import time
from typing import List, Dict

# Standard best practice for EDGAR
set_identity("Mercato App mercato@example.com")

def fetch_rolling_form_d(start_date: str, end_date: str, row_limit: int = 50) -> List[Dict]:
    """
    Implements a multi-day rolling fetch to reliably bypass volume limits.
    Iterates backwards from end_date to start_date to get the latest.
    """
    end_dt = datetime.strptime(end_date, "%Y-%m-%d")
    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    
    current_dt = end_dt
    all_results = []
    
    print(f"Starting specific multi-day rolling fetch targeting {row_limit} rows...")
    
    while current_dt >= start_dt and len(all_results) < row_limit:
        current_date_str = current_dt.strftime("%Y-%m-%d")
        print(f"Polling EDGAR for {current_date_str}...")
        
        try:
            # Note: edgartools accepts strings for dates
            daily_filings = get_filings(form="D", filing_date=current_date_str)
            filings_list = list(daily_filings)
            
            for f in filings_list:
                if len(all_results) >= row_limit:
                    break
                    
                obj = f.obj()
                data = obj.offering_data
                
                # Safe parsing logic port
                def safe_float(val):
                    if val is None or str(val).strip().lower() == 'indefinite': 
                        return 0.0
                    try: return float(val)
                    except: return 0.0
                    
                sales = getattr(data, "offering_sales_amounts", None)
                offering_amt = safe_float(getattr(sales, "total_offering_amount", 0))
                sold_amt = safe_float(getattr(sales, "total_amount_sold", 0))
                
                inv_data = getattr(data, "investors", None)
                investors = int(getattr(inv_data, "total_already_invested", 0) or 0)
                
                ind_group = getattr(data, "industry_group", None)
                industry = getattr(ind_group, "industry_group_type", "Unknown")
                
                # Extracted according to REQUIREMENTS
                all_results.append({
                    "accession_number": f.accession_no,
                    "filing_date": f.filing_date,
                    "form_type": f.form,
                    "company_name": f.company,
                    "cik": f.cik,
                    "industry": industry,
                    "total_offering": offering_amt,
                    "total_sold": sold_amt,
                    "funding_gap": offering_amt - sold_amt,
                    "investor_count": investors
                })
                
        except Exception as e:
            print(f"Skipping or error on {current_date_str}: {e}")
            
        current_dt -= timedelta(days=1)
        time.sleep(0.5) # Throttle to prevent blocks
        
    return all_results
