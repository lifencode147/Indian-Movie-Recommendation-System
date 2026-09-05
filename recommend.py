import os
import re
import json
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# =========================================================
# LOAD DATASET & POSTER CACHE PORTABLY
# =========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "Data", "movies.csv")
CACHE_PATH = os.path.join(BASE_DIR, "Data", "poster_cache.json")

if not os.path.exists(DATA_PATH):
    raise FileNotFoundError(
        f"Dataset movie file not found at expected path: {DATA_PATH}. "
        "Please ensure 'movies.csv' is placed inside the 'Data' folder."
    )

df = pd.read_csv(DATA_PATH)
df.columns = df.columns.str.strip()

poster_cache = {}
if os.path.exists(CACHE_PATH):
    try:
        with open(CACHE_PATH, "r", encoding="utf-8") as f:
            poster_cache = json.load(f)
    except Exception:
        poster_cache = {}

# =========================================================
# TITLE COLUMN
# =========================================================

if "title_x" in df.columns:
    df["title"] = df["title_x"].fillna("").astype(str).str.strip()
elif "title" in df.columns:
    df["title"] = df["title"].fillna("").astype(str).str.strip()
else:
    raise ValueError("Title column ('title_x' or 'title') not found in dataset.")

# Remove empty titles early
df = df[df["title"].str.strip() != ""].reset_index(drop=True)

# =========================================================
# IMDB ID & POSTER PATH CLEANING
# =========================================================

df["imdb_id"] = df["imdb_id"].fillna("").astype(str).str.strip() if "imdb_id" in df.columns else ""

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

df["poster_path"] = df["poster_path"].apply(clean_poster_url) if "poster_path" in df.columns else None

# =========================================================
# RATING COLUMN
# =========================================================

rating_column = None
for col in ["rating", "imdb_rating", "imdb", "imdbRating", "vote_average"]:
    if col in df.columns:
        rating_column = col
        break

if rating_column is not None:
    df["rating"] = pd.to_numeric(df[rating_column], errors="coerce")
else:
    df["rating"] = pd.NA

df["rating_missing"] = df["rating"].isna() | (df["rating"] == 0)
df["rating_clean"] = df["rating"].fillna(0.0)

# =========================================================
# YEAR COLUMN
# =========================================================

year_column = None
for col in ["year_of_release", "year", "release_year", "releaseYear", "date", "release_date"]:
    if col in df.columns:
        year_column = col
        break

if year_column is not None:
    df["year"] = pd.to_numeric(df[year_column], errors="coerce")
    if df["year"].notna().sum() == 0:
        df["year"] = df[year_column].astype(str).str.extract(r"(\d{4})")[0]
        df["year"] = pd.to_numeric(df["year"], errors="coerce")
else:
    df["year"] = 0

df["year"] = df["year"].fillna(0).astype(int)

# =========================================================
# RUNTIME & ACTORS
# =========================================================

if "runtime" in df.columns:
    df["runtime_clean"] = pd.to_numeric(df["runtime"], errors="coerce").fillna(0).astype(int)
else:
    df["runtime_clean"] = 0

if "actors" in df.columns:
    df["actors_raw"] = df["actors"].fillna("").astype(str).str.strip()
    df["actors_display"] = df["actors_raw"].apply(
        lambda x: ", ".join([a.strip() for a in x.split("|") if a.strip()]) if x else "N/A"
    )
    df["actors_text"] = df["actors_raw"].str.replace("|", " ").str.lower().str.strip()
else:
    df["actors_raw"] = ""
    df["actors_display"] = "N/A"
    df["actors_text"] = ""

# =========================================================
# TEXT COLUMNS & PLACEHOLDER CLEANING
# =========================================================

text_columns = ["genres", "story", "summary", "tagline"]
for column in text_columns:
    if column not in df.columns:
        df[column] = ""
    df[column] = df[column].fillna("").astype(str).str.strip()

_PLACEHOLDER_PATTERN = re.compile(r"add a plot\s*[»>]*", re.IGNORECASE)

for column in ["story", "summary"]:
    df[column] = df[column].apply(lambda text: _PLACEHOLDER_PATTERN.sub("", text)).str.strip()

# Combine text for TF-IDF
df["combined_text"] = (
    df["story"].str.lower() + " "
    + df["summary"].str.lower() + " "
    + df["tagline"].str.lower() + " "
    + df["actors_text"]
).str.strip()

# =========================================================
# TF-IDF & COSINE SIMILARITY
# =========================================================

vectorizer = TfidfVectorizer(
    stop_words="english",
    max_features=10000,
    ngram_range=(1, 2)
)

tfidf_matrix = vectorizer.fit_transform(df["combined_text"])
cosine_matrix = cosine_similarity(tfidf_matrix)

# =========================================================
# PRECOMPUTE GENRE SETS & DICTIONARIES FOR FAST QUERYING
# =========================================================

def parse_genres(text):
    if not text or pd.isna(text):
        return set()
    text_clean = str(text).lower().replace("|", ",")
    return {x.strip() for x in text_clean.split(",") if x.strip()}

df_genre_sets = [parse_genres(g) for g in df["genres"]]
normalized_ratings = np.minimum(df["rating_clean"].values / 10.0, 1.0)

# Pre-build fast lookup map: title_lowercase -> list of indices
title_to_indices = {}
for idx, title_val in enumerate(df["title"]):
    key = title_val.lower().strip()
    if key not in title_to_indices:
        title_to_indices[key] = []
    title_to_indices[key].append(idx)

# High-speed precomputed record dicts generation
titles_list = df["title"].tolist()
imdb_ids_list = df["imdb_id"].tolist()
posters_list = df["poster_path"].tolist()
years_list = df["year"].tolist()
ratings_missing_list = df["rating_missing"].tolist()
ratings_clean_list = df["rating_clean"].tolist()
runtimes_list = df["runtime_clean"].tolist()
genres_list = df["genres"].tolist()
actors_disp_list = df["actors_display"].tolist()
stories_list = df["story"].tolist()
summaries_list = df["summary"].tolist()
taglines_list = df["tagline"].tolist()

movie_records = []
for idx in range(len(df)):
    row_title = titles_list[idx]
    rating_clean = float(ratings_clean_list[idx])
    rating_disp = "N/A" if bool(ratings_missing_list[idx]) or rating_clean <= 0.0 else str(round(rating_clean, 1))
    year_val = years_list[idx]
    year_disp = str(year_val) if year_val > 0 else "N/A"
    runtime_val = runtimes_list[idx]
    runtime_disp = f"{runtime_val} min" if runtime_val > 0 else "N/A"
    genres_val = genres_list[idx]
    genres_disp = str(genres_val).replace("|", " | ") if genres_val else "N/A"
    story_val = stories_list[idx]
    summary_val = summaries_list[idx]
    tagline_val = taglines_list[idx]

    # Resolve poster path from cache or dataset
    resolved_poster = poster_cache.get(row_title) or posters_list[idx]

    movie_records.append({
        "index": idx,
        "title": row_title,
        "imdb_id": imdb_ids_list[idx],
        "poster_path": resolved_poster,
        "year": year_disp,
        "rating": rating_disp,
        "runtime": runtime_disp,
        "genres": genres_disp,
        "actors": actors_disp_list[idx],
        "story": story_val if story_val else "N/A",
        "summary": summary_val if summary_val else "N/A",
        "tagline": tagline_val if tagline_val else "",
        "raw_genres": genres_val,
        "clean_rating": rating_clean
    })

# =========================================================
# HELPER: GET MOVIE DETAILS BY TITLE
# =========================================================

def get_movie_details(selected_movie):
    """Returns full metadata dictionary for a selected movie title."""
    if not selected_movie or not isinstance(selected_movie, str):
        return None
    key = selected_movie.lower().strip()
    if key not in title_to_indices:
        return None
    idx = title_to_indices[key][0]
    return dict(movie_records[idx])

# =========================================================
# HELPER: SEARCH MOVIES
# =========================================================

def search_movies(query="", limit=10):
    """Searches for movies matching query in title, actors, or genres."""
    if not query or not query.strip():
        return [dict(m) for m in movie_records[:limit]]
    
    q_lower = query.lower().strip()
    matched = []
    seen = set()

    # Exact title prefix matches first
    for rec in movie_records:
        if rec["title"].lower().startswith(q_lower):
            matched.append(rec)
            seen.add(rec["index"])
            if len(matched) >= limit:
                return [dict(m) for m in matched]

    # Substring title matches
    for rec in movie_records:
        if rec["index"] not in seen and q_lower in rec["title"].lower():
            matched.append(rec)
            seen.add(rec["index"])
            if len(matched) >= limit:
                return [dict(m) for m in matched]

    # Actor / Genre matches
    for rec in movie_records:
        if rec["index"] not in seen and (q_lower in rec["actors"].lower() or q_lower in rec["genres"].lower()):
            matched.append(rec)
            seen.add(rec["index"])
            if len(matched) >= limit:
                return [dict(m) for m in matched]

    return [dict(m) for m in matched]

# =========================================================
# RECOMMEND MOVIES ENGINE
# =========================================================

def recommend_movies(
    selected_movie,
    number_of_movies=5,
    min_rating=0.0,
    preferred_genre="All Genres"
):
    """
    Recommends top N similar movies using content-based filtering:
    - 55% Content Similarity (TF-IDF + Cosine Similarity)
    - 25% Genre Overlap (Jaccard Similarity)
    - 20% IMDb Rating Score
    """
    if not selected_movie or not isinstance(selected_movie, str):
        return None

    key = selected_movie.lower().strip()
    if key not in title_to_indices:
        return None

    movie_index = title_to_indices[key][0]
    selected_genres = df_genre_sets[movie_index]

    # Vectorized Content Similarity
    content_sims = cosine_matrix[movie_index]

    # Vectorized Genre Jaccard Similarity calculation
    genre_sims = np.zeros(len(df))
    if selected_genres:
        for i, gset in enumerate(df_genre_sets):
            if gset:
                intersection_len = len(selected_genres.intersection(gset))
                union_len = len(selected_genres.union(gset))
                if union_len > 0:
                    genre_sims[i] = intersection_len / union_len

    # Preferred genre optional boost
    pref_boost = np.zeros(len(df))
    if preferred_genre and preferred_genre != "All Genres":
        pref_lower = preferred_genre.lower().strip()
        for i, gset in enumerate(df_genre_sets):
            if pref_lower in gset:
                pref_boost[i] = 1.0

    # Calculate final blended scores
    final_scores = (
        content_sims * 0.55
        + genre_sims * 0.25
        + normalized_ratings * 0.20
        + pref_boost * 0.05
    )
    final_scores = np.clip(final_scores, 0.0, 1.0)

    # Filter out selected movie index and rating threshold
    mask = (df["rating_clean"].values >= float(min_rating))
    # Exclude all indices sharing exact same title
    for same_idx in title_to_indices[key]:
        mask[same_idx] = False

    eligible_indices = np.where(mask)[0]
    if len(eligible_indices) == 0:
        return []

    # Sort eligible candidate indices by final score descending
    sorted_eligible = eligible_indices[np.argsort(-final_scores[eligible_indices])]

    # Deduplicate by title
    unique_results = []
    seen_titles = set()

    for idx in sorted_eligible:
        rec_data = movie_records[idx]
        title_key = rec_data["title"].lower().strip()
        if title_key in seen_titles:
            continue
        seen_titles.add(title_key)

        score_val = round(float(final_scores[idx]) * 100, 1)
        c_sim_val = round(float(content_sims[idx]) * 100, 1)
        g_sim_val = round(float(genre_sims[idx]) * 100, 1)

        result_item = dict(rec_data)
        result_item["similarity_score"] = score_val
        result_item["content_similarity"] = c_sim_val
        result_item["genre_similarity"] = g_sim_val
        unique_results.append(result_item)

        if len(unique_results) >= number_of_movies:
            break

    return unique_results