import base64
import urllib.parse
import urllib.request
import streamlit as st
from recommend import recommend_movies, get_movie_details, df

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Indian Movie Recommendation System",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# CACHED RECOMMENDATION ENGINE
# =========================================================

@st.cache_data(show_spinner=False)
def get_cached_recommendations(selected_movie, number_of_movies, min_rating):
    return recommend_movies(
        selected_movie=selected_movie,
        number_of_movies=number_of_movies,
        min_rating=min_rating
    )

# =========================================================
# HELPER: SVG POSTER PLACEHOLDER GENERATOR
# =========================================================

def get_svg_placeholder(title, year=""):
    """Generates a styled, crisp Base64 SVG Data URI placeholder image."""
    clean_title = str(title).replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    if len(clean_title) > 22:
        display_title = clean_title[:20] + "..."
    else:
        display_title = clean_title

    year_str = f"({year})" if year and str(year) != "N/A" else ""

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="300" height="440" viewBox="0 0 300 440">
      <defs>
        <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" style="stop-color:#1e2330;stop-opacity:1" />
          <stop offset="100%" style="stop-color:#0f1117;stop-opacity:1" />
        </linearGradient>
      </defs>
      <rect width="300" height="440" fill="url(#grad)" rx="12" stroke="#2d3748" stroke-width="2"/>
      <circle cx="150" cy="150" r="50" fill="#ff6b6b" opacity="0.15"/>
      <text x="150" y="165" fill="#ff6b6b" font-size="52" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" text-anchor="middle">🎬</text>
      <text x="150" y="260" fill="#ffffff" font-size="18" font-weight="700" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" text-anchor="middle">{display_title}</text>
      <text x="150" y="290" fill="#e2e8f0" font-size="14" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" text-anchor="middle">{year_str}</text>
      <rect x="75" y="320" width="150" height="28" fill="#ff6b6b" opacity="0.2" rx="14"/>
      <text x="150" y="339" fill="#ff8e8e" font-size="12" font-weight="600" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" text-anchor="middle">POSTER N/A</text>
    </svg>'''
    encoded = base64.b64encode(svg.encode("utf-8")).decode("utf-8")
    return f"data:image/svg+xml;base64,{encoded}"

# =========================================================
# HELPER: POSTER URL BUILDER & HTML CONTAINER
# =========================================================

def get_poster_urls(raw_path):
    """
    Constructs primary (direct original file link) and secondary (raw thumbnail) URLs.
    """
    if not raw_path or not isinstance(raw_path, str) or str(raw_path).strip().lower() in ("nan", "null", "none", "0"):
        return None, None
    url = str(raw_path).strip()
    if "flag_of_india" in url.lower() or not url.startswith(("http://", "https://")):
        return None, None

    primary = url
    secondary = url

    if "upload.wikimedia.org" in url and "/thumb/" in url:
        parts = url.split("/")
        if len(parts) >= 8:
            primary = "/".join(parts[:-1]).replace("/thumb/", "/")
            secondary = url

    # Quote path for special characters or spaces
    try:
        parsed = urllib.parse.urlparse(primary)
        encoded_path = urllib.parse.quote(parsed.path)
        primary = urllib.parse.urlunparse((
            parsed.scheme, parsed.netloc, encoded_path,
            parsed.params, parsed.query, parsed.fragment
        ))
    except Exception:
        pass

    try:
        parsed_sec = urllib.parse.urlparse(secondary)
        encoded_sec_path = urllib.parse.quote(parsed_sec.path)
        secondary = urllib.parse.urlunparse((
            parsed_sec.scheme, parsed_sec.netloc, encoded_sec_path,
            parsed_sec.params, parsed_sec.query, parsed_sec.fragment
        ))
    except Exception:
        pass

    return primary, secondary

def render_poster_html(poster_path, title, year="", height=340):
    """
    Renders styled HTML image container with inline onerror JS fallback.
    - Tries direct primary image URL first.
    - If primary fails, onerror tries secondary thumbnail URL.
    - If secondary also fails or poster_path is missing/invalid, falls back to crisp SVG Data URI.
    """
    placeholder_uri = get_svg_placeholder(title, year)
    primary_url, secondary_url = get_poster_urls(poster_path)

    if not primary_url:
        src_url = placeholder_uri
        onerror_js = ""
    else:
        src_url = primary_url
        if secondary_url and secondary_url != primary_url:
            onerror_js = f"if (this.src !== '{secondary_url}') {{ this.src = '{secondary_url}'; }} else {{ this.src = '{placeholder_uri}'; }}"
        else:
            onerror_js = f"this.onerror=null; this.src='{placeholder_uri}';"

    html = f'''
    <div style="width:100%; height:{height}px; border-radius:12px; overflow:hidden; background:#161b26; border:1px solid #2b3548; display:flex; align-items:center; justify-content:center; margin-bottom:12px;">
        <img src="{src_url}" 
             alt="{title}" 
             onerror="{onerror_js}" 
             style="width:100%; height:100%; object-fit:cover; display:block;" />
    </div>
    '''
    return html

# =========================================================
# CUSTOM STYLING (CSS)
# =========================================================

st.markdown("""
<style>
.stApp {
    background-color: #0d0f14;
    color: #e2e8f0;
}

.block-container {
    max-width: 1400px;
    padding-top: 1.5rem;
    padding-bottom: 4rem;
}

/* Header Banner */
.hero-container {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem 1rem;
    background: linear-gradient(135deg, #1a1f2c 0%, #0d0f14 100%);
    border-radius: 16px;
    border: 1px solid #2d3748;
    margin-bottom: 2rem;
    box-shadow: 0 10px 30px rgba(0,0,0,0.5);
}

.main-title {
    font-size: 42px;
    font-weight: 800;
    background: linear-gradient(90deg, #ff6b6b, #fca5a5);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 8px;
    letter-spacing: -0.5px;
}

.subtitle {
    color: #94a3b8;
    font-size: 16px;
    margin-bottom: 0px;
}

/* Stat Box */
.stat-card {
    background: #161b26;
    border: 1px solid #262f40;
    border-radius: 12px;
    padding: 1.2rem;
    text-align: center;
}

.stat-icon {
    font-size: 28px;
    margin-bottom: 4px;
}

.stat-number {
    font-size: 24px;
    font-weight: 800;
    color: #ffffff;
}

.stat-label {
    color: #94a3b8;
    font-size: 13px;
    font-weight: 500;
}

/* Selected Movie Card */
.showcase-card {
    background: linear-gradient(145deg, #181d28 0%, #11151f 100%);
    border: 1px solid #2b3548;
    border-radius: 16px;
    padding: 1.8rem;
    margin-bottom: 2rem;
    box-shadow: 0 8px 24px rgba(0,0,0,0.4);
}

.showcase-title {
    font-size: 32px;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 6px;
}

.showcase-tagline {
    font-size: 15px;
    font-style: italic;
    color: #ff8e8e;
    margin-bottom: 15px;
}

.badge {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 700;
    margin-right: 8px;
    margin-bottom: 8px;
}

.badge-rating {
    background: #14532d;
    color: #4ade80;
    border: 1px solid #16a34a;
}

.badge-year {
    background: #1e293b;
    color: #cbd5e1;
    border: 1px solid #334155;
}

.badge-runtime {
    background: #311b92;
    color: #c084fc;
    border: 1px solid #6b21a8;
}

.meta-header {
    color: #94a3b8;
    font-size: 13px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-top: 10px;

}

.meta-value {
    color: #f1f5f9;
    font-size: 15px;
    line-height: 1.5;
}

/* Recommendation Cards */
.rec-card-header {
    font-size: 11px;
    font-weight: 800;
    color: #ff6b6b;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-bottom: 6px;
}

.rec-movie-title {
    font-size: 18px;
    font-weight: 750;
    color: #ffffff;
    margin-top: 4px;
    margin-bottom: 8px;
    min-height: 48px;
    line-height: 1.3;
}

.similarity-badge {
    font-size: 17px;
    font-weight: 800;
    color: #ff6b6b;
}

/* Footer */
.footer {
    text-align: center;
    color: #64748b;
    font-size: 14px;
    padding-top: 2rem;
    border-top: 1px solid #1e293b;
    margin-top: 3rem;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# SESSION STATE INITIALIZATION
# =========================================================

movie_titles = sorted(df["title"].dropna().astype(str).str.strip().unique().tolist())

if "selected_movie" not in st.session_state:
    st.session_state["selected_movie"] = "3 Idiots" if "3 Idiots" in movie_titles else movie_titles[0]

# =========================================================
# SIDEBAR CONTROLS
# =========================================================

with st.sidebar:
    st.title("🎛️ Settings & Filters")
    st.markdown("Customize recommendation engine parameters.")
    st.divider()

    number_of_movies = st.slider(
        "🎯 Number of Recommendations",
        min_value=3,
        max_value=12,
        value=6,
        step=1
    )

    min_rating = st.slider(
        "⭐ Minimum IMDb Rating",
        min_value=0.0,
        max_value=9.0,
        value=0.0,
        step=0.5
    )

    st.divider()
    st.subheader("💡 Score Weighting")
    st.markdown("""
    - **55%** Content (TF-IDF Story/Tagline/Cast)
    - **25%** Genre Overlap (Jaccard Index)
    - **20%** IMDb Audience Rating
    """)
    st.divider()
    st.caption("🚀 Powered by Python, Scikit-Learn, Flask & Streamlit")

# =========================================================
# HERO HEADER
# =========================================================

st.markdown("""
<div class="hero-container">
    <div class="main-title">🎬 Indian Movie Recommendation System</div>
    <div class="subtitle">Discover relevant Indian movies powered by Content-Based Machine Learning & Natural Language Processing</div>
</div>
""", unsafe_allow_html=True)

# =========================================================
# STATS ROW
# =========================================================

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f'''
    <div class="stat-card">
        <div class="stat-icon">🎬</div>
        <div class="stat-number">{len(df):,}</div>
        <div class="stat-label">Movies Catalog</div>
    </div>
    ''', unsafe_allow_html=True)

with c2:
    st.markdown('''
    <div class="stat-card">
        <div class="stat-icon">🧠</div>
        <div class="stat-number">Content-Based</div>
        <div class="stat-label">Recommendation Engine</div>
    </div>
    ''', unsafe_allow_html=True)

with c3:
    st.markdown('''
    <div class="stat-card">
        <div class="stat-icon">⚡</div>
        <div class="stat-number">TF-IDF + Cosine</div>
        <div class="stat-label">ML Vectorization</div>
    </div>
    ''', unsafe_allow_html=True)

with c4:
    st.markdown('''
    <div class="stat-card">
        <div class="stat-icon">🎭</div>
        <div class="stat-number">Multi-Feature</div>
        <div class="stat-label">Genre & Cast Blending</div>
    </div>
    ''', unsafe_allow_html=True)

st.write("")

# =========================================================
# MOVIE SEARCH & SELECTION SECTION
# =========================================================

st.header("🔍 Find Your Favorite Movie")

# Find index of current selected movie in dropdown
current_index = 0
if st.session_state["selected_movie"] in movie_titles:
    current_index = movie_titles.index(st.session_state["selected_movie"])

col_select, col_btn = st.columns([4, 1])

with col_select:
    user_choice = st.selectbox(
        "Search or select a movie from the dataset:",
        movie_titles,
        index=current_index,
        key="movie_dropdown"
    )
    if user_choice != st.session_state["selected_movie"]:
        st.session_state["selected_movie"] = user_choice

with col_btn:
    st.write("")
    st.write("")
    trigger_recommendation = st.button(
        "🎯 Recommend",
        type="primary",
        use_container_width=True
    )

selected_title = st.session_state["selected_movie"]
selected_details = get_movie_details(selected_title)

# =========================================================
# SELECTED MOVIE SHOWCASE PANEL
# =========================================================

if selected_details:
    st.write("")
    st.subheader("📌 Selected Movie Details")
    
    with st.container():
        st.markdown('<div class="showcase-card">', unsafe_allow_html=True)
        img_col, info_col = st.columns([1, 3])

        with img_col:
            showcase_html = render_poster_html(
                selected_details["poster_path"],
                selected_details["title"],
                selected_details["year"],
                height=420
            )
            st.markdown(showcase_html, unsafe_allow_html=True)

        with info_col:
            st.markdown(f'<div class="showcase-title">{selected_details["title"]}</div>', unsafe_allow_html=True)
            
            if selected_details["tagline"]:
                st.markdown(f'<div class="showcase-tagline">"{selected_details["tagline"]}"</div>', unsafe_allow_html=True)

            # Badges
            rating_disp = selected_details["rating"]
            rating_html = f'<span class="badge badge-rating">⭐ IMDb {rating_disp}</span>'
            year_html = f'<span class="badge badge-year">📅 {selected_details["year"]}</span>'
            runtime_html = f'<span class="badge badge-runtime">⏱️ {selected_details["runtime"]}</span>'
            st.markdown(f'{rating_html} {year_html} {runtime_html}', unsafe_allow_html=True)

            st.markdown('<div class="meta-header">🎭 Genres</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="meta-value">{selected_details["genres"]}</div>', unsafe_allow_html=True)

            st.markdown('<div class="meta-header">👥 Cast / Actors</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="meta-value">{selected_details["actors"]}</div>', unsafe_allow_html=True)

            st.markdown('<div class="meta-header">📖 Story / Summary</div>', unsafe_allow_html=True)
            story_text = selected_details["story"] if selected_details["story"] != "N/A" else selected_details["summary"]
            st.markdown(f'<div class="meta-value">{story_text}</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# RECOMMENDATION RESULTS GRID
# =========================================================

st.divider()
st.header("🍿 Recommended Movies for You")

recommendations = get_cached_recommendations(
    selected_movie=selected_title,
    number_of_movies=number_of_movies,
    min_rating=min_rating
)

if recommendations is None:
    st.error("❌ Movie not found in the dataset.")
elif len(recommendations) == 0:
    st.warning("⚠️ No matching recommendations found for the given rating filter criteria.")
else:
    st.markdown(f"Displaying top **{len(recommendations)}** movies similar to **{selected_title}**:")
    st.write("")

    # Display cards in grid of 3 columns
    cols_per_row = 3
    for i in range(0, len(recommendations), cols_per_row):
        row_recs = recommendations[i:i + cols_per_row]
        cols = st.columns(cols_per_row)

        for j, rec in enumerate(row_recs):
            rec_idx = i + j
            with cols[j]:
                with st.container(border=True):
                    # Rank tag
                    st.markdown(f'<div class="rec-card-header">#{rec_idx + 1} RECOMMENDED</div>', unsafe_allow_html=True)
                    
                    # HTML Poster Card
                    rec_poster_html = render_poster_html(
                        rec["poster_path"],
                        rec["title"],
                        rec["year"],
                        height=340
                    )
                    st.markdown(rec_poster_html, unsafe_allow_html=True)

                    # Title
                    st.markdown(f'<div class="rec-movie-title">🎬 {rec["title"]}</div>', unsafe_allow_html=True)

                    # Badges
                    st.markdown(
                        f'<span class="badge badge-rating">⭐ {rec["rating"]}</span> '
                        f'<span class="badge badge-year">📅 {rec["year"]}</span>',
                        unsafe_allow_html=True
                    )

                    st.markdown(f'<div class="meta-header">🎭 Genre</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="meta-value">{rec["genres"]}</div>', unsafe_allow_html=True)

                    st.markdown(f'<div class="meta-header">👥 Cast</div>', unsafe_allow_html=True)
                    cast_short = rec["actors"][:45] + "..." if len(rec["actors"]) > 45 else rec["actors"]
                    st.markdown(f'<div class="meta-value">{cast_short}</div>', unsafe_allow_html=True)

                    st.write("")
                    # Similarity Score
                    sim_val = float(rec["similarity_score"])
                    st.markdown(f'<div class="similarity-badge">🔥 Similarity: {sim_val:.1f}%</div>', unsafe_allow_html=True)
                    st.progress(min(max(sim_val / 100.0, 0.0), 1.0))

                    # Score breakdown expander
                    with st.expander("📊 Score Breakdown"):
                        st.write(f"• **Content Match**: {rec['content_similarity']}%")
                        st.write(f"• **Genre Overlap**: {rec['genre_similarity']}%")
                        st.write(f"• **IMDb Rating**: {rec['rating']}")

                    # Clickable button to switch to this movie
                    btn_key = f"btn_{rec['index']}_{rec_idx}"
                    if st.button(f"🎯 Select Movie", key=btn_key, use_container_width=True):
                        st.session_state["selected_movie"] = rec["title"]
                        st.rerun()

# =========================================================
# ALGORITHM EXPLANATION SECTION
# =========================================================

st.write("")
st.divider()

with st.expander("🧠 How does this recommendation engine work?"):
    st.markdown("""
    ### 1. Data Cleaning & Feature Extraction
    The system extracts key textual metadata for each movie:
    - **Story & Summary**: Core plot description (scraped placeholder strings like `"add a plot »"` are automatically stripped).
    - **Tagline**: Promotional tagline.
    - **Cast / Actors**: List of main actors in the movie.
    - **Genres**: Categorical tags (Action, Drama, Comedy, etc.).

    ---

    ### 2. TF-IDF Text Vectorization (Natural Language Processing)
    We use `scikit-learn`'s `TfidfVectorizer` (unigrams + bigrams, English stop-words removed, 10,000 max features) to convert the combined story, tagline, and cast into numerical feature vectors.
    - **Term Frequency (TF)** measures how often a word occurs in a plot.
    - **Inverse Document Frequency (IDF)** down-weights common filler words while boosting distinctive plot/actor keywords.

    ---

    ### 3. Cosine Similarity Calculation
    Cosine Similarity measures the cosine of the angle between two multi-dimensional TF-IDF vectors:
    $$\\text{Cosine Similarity} = \\frac{A \\cdot B}{\\|A\\| \\|B\\|}$$
    This compares plot/actor topics mathematically, independent of document length.

    ---

    ### 4. Multi-Signal Scoring Blend
    The final similarity score is calculated as a weighted combination:
    $$\\text{Final Score} = (0.55 \\times \\text{Content Similarity}) + (0.25 \\times \\text{Genre Jaccard Similarity}) + (0.20 \\times \\text{IMDb Rating Score})$$
    - **55% Content Match**: Plot and cast similarity.
    - **25% Genre Match**: Jaccard index of shared genres.
    - **20% Audience Rating**: IMDb rating normalized to a 0–1 scale.

    ---

    ### 5. Safe Deduplication & Filtering
    - The selected movie is explicitly excluded by index and title.
    - Candidate movies are sorted descending by final score.
    - Duplicate movie entries are removed before rendering the top recommendations.
    """)

# =========================================================
# FOOTER
# =========================================================

st.markdown("""
<div class="footer">
    🇮🇳 <b>Indian Movie Recommendation System</b><br>
    Built with Python • Pandas • Scikit-learn • Flask REST API • Streamlit UI<br>
    🤖 Content-Based Machine Learning Architecture
</div>
""", unsafe_allow_html=True)