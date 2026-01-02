import requests
import time
from supabase import create_client, Client
from config import API_KEY, BASE_URL, SUPABASE_URL, SUPABASE_KEY

# Initialize Supabase Client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def fetch_and_store_competitions():
    """
    Fetches competition data and performs a batch upsert into Supabase.
    Includes error handling for network jitter and server errors.
    """
    max_retries = 3
    params = {"api_key": API_KEY}
    
    for attempt in range(max_retries):
        try:
            print(f"📡 Attempt {attempt + 1}: Fetching competitions from Sportradar...")
            
            # Use a timeout to handle the connection spikes you saw earlier
            response = requests.get(BASE_URL, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            competitions = data.get('competitions', [])
            
            if not competitions:
                print("⚠️ No competition data found.")
                return

            print(f"📦 Preparing {len(competitions)} competitions for upload...")

            # Build a list of dictionaries for a single batch upsert
            comp_list = []
            for item in competitions:
                comp_list.append({
                    "competition_id": item.get('id'),
                    "competition_name": item.get('name'),
                    "gender": item.get('gender'),
                    "category_id": item.get('category', {}).get('id')
                })

            # Optimal Step: Upsert the entire list at once (much faster than a loop)
            # Table name must be lowercase 'competitions'
            supabase.table("competitions").upsert(comp_list).execute()

            print(f"✅ Success! {len(comp_list)} competitions saved to Supabase.")
            return

        except requests.exceptions.HTTPError as http_err:
            # Handle temporary 500/502 errors from Cloudflare/Supabase
            if response.status_code in [500, 502, 503, 504]:
                wait = (attempt + 1) * 10
                print(f"⚠️ Server busy ({response.status_code}). Retrying in {wait}s...")
                time.sleep(wait)
            else:
                print(f"❌ API Error: {http_err}")
                break
                
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
            wait = (attempt + 1) * 5
            print(f"⚠️ Network unstable. Retrying in {wait}s...")
            time.sleep(wait)
            
        except Exception as e:
            # Handle the specific PGRST205 error for table naming
            if "PGRST205" in str(e):
                print("❌ Error: Use lowercase 'competitions' as the table name.")
            else:
                print(f"❌ Unexpected Error: {e}")
            break

if __name__ == "__main__":
    fetch_and_store_competitions()