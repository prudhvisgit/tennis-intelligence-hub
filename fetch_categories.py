import requests
import time
from supabase import create_client, Client
from config import API_KEY, BASE_URL, SUPABASE_URL, SUPABASE_KEY

# Initialize Supabase Client once
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def fetch_and_store_categories():
    """
    Fetches competition data from Sportradar and upserts categories to Supabase.
    Includes exponential backoff for network stability.
    """
    max_retries = 3
    params = {"api_key": API_KEY}
    
    for attempt in range(max_retries):
        try:
            print(f"📡 Attempt {attempt + 1}: Contacting Sportradar API...")
            
            # Use a session or a direct request with a generous timeout
            response = requests.get(BASE_URL, params=params, timeout=30)
            
            # This will catch 401, 403, and 500 errors
            response.raise_for_status() 
            
            data = response.json()
            competitions = data.get('competitions', [])
            
            if not competitions:
                print("⚠️ No competitions found in the API response.")
                return

            # Extract unique categories to minimize database calls
            unique_categories = {}
            for item in competitions:
                cat = item.get('category')
                if cat and cat.get('id'):
                    unique_categories[cat['id']] = cat.get('name')

            print(f"📦 Processing {len(unique_categories)} unique categories...")

            # Batch the data for Supabase
            category_list = [
                {"category_id": cid, "category_name": cname} 
                for cid, cname in unique_categories.items()
            ]

            # Upsert into Supabase (lowercase table name)
            # Using .upsert() on a list is more efficient than one-by-one
            result = supabase.table("categories").upsert(category_list).execute()
            
            print(f"✅ Success! Database updated.")
            return

        except requests.exceptions.HTTPError as http_err:
            # Handle the 500 Internal Server Error (Cloudflare/Supabase)
            if response.status_code in [500, 502, 503, 504]:
                wait = (attempt + 1) * 10
                print(f"⚠️ Server Error ({response.status_code}). Retrying in {wait}s...")
                time.sleep(wait)
            else:
                print(f"❌ API Error: {http_err}")
                break
                
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
            wait = (attempt + 1) * 5
            print(f"⚠️ Network issue. Retrying in {wait}s...")
            time.sleep(wait)
            
        except Exception as e:
            # Check for common Supabase case-sensitivity errors in the message
            error_msg = str(e)
            if "PGRST205" in error_msg:
                print("❌ Table Name Error: Ensure your table is named 'categories' (lowercase).")
            else:
                print(f"❌ Unexpected Error: {e}")
            break

if __name__ == "__main__":
    fetch_and_store_categories()