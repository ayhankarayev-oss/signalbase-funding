import httpx
import asyncio
from core.config import settings

# System enforcement stability
APIFY_API_KEY = settings.APIFY_API_KEY
ACTOR_URL = "https://api.apify.com/v2/acts/signalbase~signalbase-funding/run-sync-get-dataset-items"

def normalize_signalbase_response(resp):
    if isinstance(resp, list):
        return resp
    if isinstance(resp, dict):
        return resp.get("data", [])
    return []

async def fetch_funding_signals(signal_type: str, filters: dict, limit: int):
    # Enforce safe limits
    safe_limit = min(int(limit), 20) if limit else 10
        
    # [STRICT PAYLOAD SANITIZATION] Use 'if v' to drop all empty strings and falsey values
    payload_filters = {k: v for k, v in filters.items() if v}
    
    payload = {
        **payload_filters,
        "signalType": "funding", 
        "limit": safe_limit
    }
    
    url = f"{ACTOR_URL}?token={APIFY_API_KEY}&wait=60"
    headers = {"Content-Type": "application/json"}
    
    print(f"[DEBUG] Dispatching to Apify Pipeline: {url}")
    print(f"[DEBUG] Sanitized Payload: {payload}")
    
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            print(f"[DEBUG] Apify Status Code: {response.status_code}")
            
            if response.status_code == 200:
                raw_data = response.json()
                results = normalize_signalbase_response(raw_data)
                
                # ENFORCE LIMIT LOCALLY as safety measure
                results = results[:safe_limit]
                
                print(f"DEBUG: Processed {len(results)} items (Requested: {safe_limit})")
                if len(results) == 0:
                    print(f"DEBUG: Empty Result Body (Possible over-filtering): {raw_data}")
                return {"success": True, "data": results}
            
            elif response.status_code == 201:
                try:
                    run_data = response.json()
                    
                    # 201 Early Data Trap
                    potential_data = normalize_signalbase_response(run_data)
                    if isinstance(potential_data, list) and len(potential_data) > 0 and not isinstance(potential_data[0], str):
                         return {"success": True, "data": potential_data[:safe_limit]}
                    elif isinstance(run_data, list):
                         return {"success": True, "data": run_data[:safe_limit]}
                    
                    run_info = run_data.get("data", run_data) if isinstance(run_data, dict) else run_data
                    if isinstance(run_info, list):
                         return {"success": True, "data": run_info[:safe_limit]}

                    if not isinstance(run_info, dict):
                        return {"success": False, "error": f"Unexpected Apify 201 response type", "details": str(run_data)}

                    run_id = run_info.get("id")
                    dataset_id = run_info.get("defaultDatasetId")
                    
                    if not run_id or not dataset_id:
                        return {"success": False, "error": "Malformed Apify run data", "details": str(run_data)}
                        
                    print(f"[DEBUG] Sync wait exceeded. Polling Run ID: {run_id}")
                    result = await poll_apify_run(client, run_id, dataset_id, APIFY_API_KEY)
                    if result.get("success"):
                        result["data"] = result["data"][:safe_limit]
                    return result

                except Exception as e:
                    return {"success": False, "error": str(e), "details": response.text[:500]}
            
            else:
                return {
                    "success": False,
                    "error": f"Apify error (status {response.status_code})",
                    "details": response.text
                }
                
    except Exception as e:
        print(f"[ERROR] Network breakdown: {str(e)}")
        return {"success": False, "error": f"Network error: {str(e)}"}

async def poll_apify_run(client, run_id, dataset_id, api_key):
    status_url = f"https://api.apify.com/v2/actor-runs/{run_id}?token={api_key}"
    items_url = f"https://api.apify.com/v2/datasets/{dataset_id}/items?token={api_key}"
    
    max_retries = 60 # 120 seconds maximum polling time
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
