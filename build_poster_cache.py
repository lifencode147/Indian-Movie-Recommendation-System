import os
import json
import urllib.request
import urllib.parse
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "Data", "movies.csv")
CACHE_PATH = os.path.join(BASE_DIR, "Data", "poster_cache.json")

df = pd.read_csv(DATA_PATH)

poster_cache = {}
if os.path.exists(CACHE_PATH):
    try:
        with open(CACHE_PATH, "r", encoding="utf-8") as f:
            poster_cache = json.load(f)
    except Exception:
        poster_cache = {}

def get_wiki_slug(wiki_url):
    if pd.isna(wiki_url) or not str(wiki_url).startswith("http"):
        return None
    return str(wiki_url).split("/wiki/")[-1]

def clean_poster_url(val):
    if pd.isna(val):
        return None
    val_str = str(val).strip()
    if not val_str or val_str.lower() in ("nan", "null", "none", "0"):
        return None
    if "flag_of_india" in val_str.lower():
        return None
    if not (val_str.startswith("http://") or val_str.startswith("https://")):
        return None

    if "upload.wikimedia.org" in val_str and "/thumb/" in val_str:
        parts = val_str.split("/")
        if len(parts) >= 8:
            return "/".join(parts[:-1]).replace("/thumb/", "/")
    return val_str

headers = {'User-Agent': 'MovieRecommenderBot/1.0 (contact: student@example.com)'}

def fetch_wiki_api_poster(title, slug):
    try:
        api_endpoint = f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(slug)}"
        req = urllib.request.Request(api_endpoint, headers=headers)
        with urllib.request.urlopen(req, timeout=1.5) as resp:
            data = json.loads(resp.read())
            api_url = data.get("thumbnail", {}).get("source")
            if api_url:
                return title, api_url.split("?")[0]
    except Exception:
        pass
    return title, None

# First pass: assign direct clean URLs
to_fetch = []
for idx, row in df.iterrows():
    title = str(row["title_x"]).strip()
    if not title:
        continue

    if title in poster_cache and poster_cache[title]:
        continue

    direct_url = clean_poster_url(row["poster_path"]) if "poster_path" in row else None
    if direct_url:
        poster_cache[title] = direct_url
    else:
        slug = get_wiki_slug(row["wiki_link"]) if "wiki_link" in row else None
        if slug:
            to_fetch.append((title, slug))

print(f"Direct dataset posters cached: {len(poster_cache)}. Fetching {len(to_fetch)} missing via Wikipedia REST API...")

# Multithreaded pass for missing movies
with ThreadPoolExecutor(max_workers=25) as executor:
    futures = [executor.submit(fetch_wiki_api_poster, t, s) for t, s in to_fetch]
    for future in as_completed(futures):
        t, url = future.result()
        poster_cache[t] = url

# Save updated poster_cache.json
with open(CACHE_PATH, "w", encoding="utf-8") as f:
    json.dump(poster_cache, f, indent=2, ensure_ascii=False)

valid_count = sum(1 for v in poster_cache.values() if v)
print(f"Completed! Total movies with valid posters: {valid_count} / {len(df)} ({valid_count/len(df)*100:.1f}%)")
print(f"Saved poster cache to: {CACHE_PATH}")
