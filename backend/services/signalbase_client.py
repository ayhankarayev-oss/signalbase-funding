import httpx
import asyncio
from core.config import settings

# System enforcement stability
APIFY_API_KEY = settings.APIFY_API_KEY
BASE_ACTOR_URL = "https://api.apify.com/v2/acts/signalbase~"

ACTOR_SLUGS = {
    "funding": "signalbase-funding",
    "acquisitions": "signalbase-acquisitions",
    "hiring": "signalbase-hiring",
    "job_changes": "signalbase-job-changes",
    "investors": "signalbase-investors",
    "companies": "signalbase-companies"
}

def normalize_signalbase_response(resp):
    if isinstance(resp, list):
        return resp
    if isinstance(resp, dict):
        return resp.get("data", [])
    return []

async def fetch_signalbase_data(sub_tab: str, filters: dict, limit: int):
    # Enforce safe limits and strict type
    try:
        safe_limit = min(int(limit), 20) if limit else 10
    except:
        safe_limit = 10
        
    actor_slug = ACTOR_SLUGS.get(sub_tab, "signalbase-funding")
    
    # [HARDENED PIPELINE] Strict sanitization and logic migration
    # Special: Every endpoint must use int limit and str countries
    payload_filters = {k: v for k, v in filters.items() if v and v != ""}
    
    # [LOGIC ENFORCEMENT] Ensure countries is str for Apify compatibility
    if "countries" in payload_filters and isinstance(payload_filters["countries"], list):
        payload_filters["countries"] = payload_filters["countries"][0] if payload_filters["countries"] else ""

    payload = {
        **payload_filters,
        "signalType": sub_tab if sub_tab != "funding" else "funding", 
        "limit": safe_limit
    }
    
    url = f"{BASE_ACTOR_URL}{actor_slug}/run-sync-get-dataset-items?token={APIFY_API_KEY}&wait=60"
    headers = {"Content-Type": "application/json"}
    
    print(f"SENT PAYLOAD ({sub_tab}): {payload}")
    
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            print(f"APIFY RESPONSE: {response.status_code}")
            
            if response.status_code in [200, 201]:
                raw_data = response.json()
                
                # Check for 201 polling if needed (handled by normalize for simplicity if possible, 
                # but better to reuse the robust polling logic)
                if response.status_code == 201:
                    results = await handle_201_response(client, raw_data, safe_limit)
                else:
                    results = normalize_signalbase_response(raw_data)
                
                # [SAFE-START FALLBACK]
                # For 'investors' and 'companies', if subcategories=fintech returns 0, try search=fintech
                if len(results) == 0 and sub_tab in ["investors", "companies"] and filters.get("subcategories") == "fintech":
                    print(f"FALLBACK TRIGGERED for {sub_tab}: No results for subcategory 'fintech'. Retrying with search.")
                    fallback_filters = {**filters}
                    fallback_filters.pop("subcategories", None)
                    fallback_filters["search"] = "fintech"
                    return await fetch_signalbase_data(sub_tab, fallback_filters, limit)

                # ENFORCE LIMIT LOCALLY
                results = results[:safe_limit]
                return {"success": True, "data": results}
            
            else:
                print(f"APIFY ERROR BODY: {response.text[:500]}")
                return {
                    "success": False,
                    "error": f"Apify error (status {response.status_code})",
                    "details": response.text[:500]
                }
                
    except Exception as e:
        print(f"[ERROR] Network breakdown: {str(e)}")
        return {"success": False, "error": f"Network error: {str(e)}"}

async def handle_201_response(client, run_data, safe_limit):
    potential_data = normalize_signalbase_response(run_data)
    if isinstance(potential_data, list) and len(potential_data) > 0 and not isinstance(potential_data[0], str):
        return potential_data[:safe_limit]
    
    run_info = run_data.get("data", run_data) if isinstance(run_data, dict) else run_data
    run_id = run_info.get("id")
    dataset_id = run_info.get("defaultDatasetId")
    
    if not run_id or not dataset_id:
        return []
        
    print(f"[DEBUG] Sync wait exceeded. Polling Run ID: {run_id}")
    result = await poll_apify_run(client, run_id, dataset_id, APIFY_API_KEY)
    return result.get("data", []) if result.get("success") else []

async def poll_apify_run(client, run_id, dataset_id, api_key):
    status_url = f"https://api.apify.com/v2/actor-runs/{run_id}?token={api_key}"
    items_url = f"https://api.apify.com/v2/datasets/{dataset_id}/items?token={api_key}"
    
    max_retries = 60 
    for i in range(max_retries):
        try:
            await asyncio.sleep(2)
            resp = await client.get(status_url)
            if resp.status_code == 200:
                run_info = resp.json().get("data", {})
                status = run_info.get("status")
                print(f"[DEBUG] Polling {run_id} (Attempt {i+1}): {status}")
                
                if status == "SUCCEEDED":
                    data_resp = await client.get(items_url)
                    if data_resp.status_code == 200:
                        results = normalize_signalbase_response(data_resp.json())
                        return {"success": True, "data": results}
                    return {"success": False, "error": "Failed to fetch dataset items"}
                elif status in ["FAILED", "ABORTED", "TIMED-OUT"]:
                    return {"success": False, "error": f"Run finished remotely with status: {status}"}
        except Exception as e:
            print(f"[ERROR] Engine polling exception: {str(e)}")
            
    return {"success": False, "error": "Polling timeout (120s exceeded)"}
