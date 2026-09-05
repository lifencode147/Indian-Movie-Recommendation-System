# 🎬 Indian Movie Recommendation System

An end-to-end, content-based **Movie Recommendation System** built using Python, Pandas, Scikit-Learn, Flask REST API, and Streamlit.

---

## 📌 Project Overview

This project recommends Indian movies similar to any movie selected by the user. It analyzes rich textual and categorical metadata from a catalog of **4,330 Indian movies**, including:

- 🎭 **Genres** (Action, Comedy, Drama, Romance, etc.)
- 👥 **Cast / Actors** (Main actors & ensemble cast)
- 📖 **Story & Summary** (Plot descriptions)
- 🏷️ **Taglines** (Promotional loglines)
- 📅 **Year of Release**
- ⏱️ **Runtime**
- ⭐ **IMDb Rating**
- 🖼️ **Movie Posters** (With automatic SVG fallback placeholders for missing/broken URLs)

The system uses **Term Frequency–Inverse Document Frequency (TF-IDF)** and **Cosine Similarity** to compare plot and cast vectors, blended with **Jaccard Genre Overlap** and **IMDb Ratings** for a balanced recommendation score.

---

## 🚀 Key Features

- 🇮🇳 **Comprehensive Indian Catalog**: 4,330 Indian/Bollywood movies with complete metadata.
- 🔍 **Interactive Movie Search**: Fast search and selection by title, actor, or genre.
- 🎯 **Clickable Movie Cards**: Click any recommendation card to instantly select it and get new recommendations.
- 🖼️ **Poster Handling & SVG Fallbacks**: Displays high-quality poster images where available and clean, dynamic SVG poster cards for movies missing poster URLs.
- 📊 **Transparent Score Breakdown**: View the exact contribution of Content Match (55%), Genre Overlap (25%), and IMDb Rating (20%).
- 🌐 **Dual Serving Options**:
  - **Streamlit Web Application** (`app.py`): Interactive UI with hero banner, stat cards, showcase panel, grid layout, and score expanders.
  - **Flask REST API Backend** (`api.py`): Clean JSON endpoints for searching movies and retrieving recommendations programmatically.
- 🚫 **No Self-Recommendations & Duplicate-Free**: Excludes the selected movie and filters out duplicate dataset rows automatically.
- ⚡ **High Performance**: Optimized vectorized similarity engine running queries in **~10ms**.

---

## 🛠️ Technologies Used

- **Language**: Python 3.10+
- **Data Manipulation**: Pandas, NumPy
- **Machine Learning & NLP**: Scikit-Learn (`TfidfVectorizer`, `cosine_similarity`)
- **Backend API Framework**: Flask, Flask-CORS
- **Frontend UI Framework**: Streamlit
- **Environment & Pathing**: Cross-platform portable path management (`os.path`)

---

## 📂 Project Structure

```text
Movie Recommendation System/
│
├── app.py              # Streamlit Web UI Application
├── api.py              # Flask REST API Server
├── recommend.py        # Core Recommendation Engine & Data Cleaning
├── test_system.py      # Automated Test Suite (Unit & Integration Tests)
├── requirements.txt    # Python Project Dependencies
├── README.md           # Project Documentation & Guide
│
└── Data/
    └── movies.csv      # Indian Movies Dataset (4,330 rows, 18 columns)
```

---

## ⚙️ Installation & Setup

1. **Clone or open project directory**:
   Ensure `movies.csv` is located inside the `Data/` folder next to `recommend.py`.

2. **Create and activate a virtual environment** (recommended):
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux/macOS:
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## ▶️ Running the Application

### Option A: Streamlit Interactive Web Interface

Launch the Streamlit web application:

```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501` to use the discovery web UI.

### Option B: Flask REST API Backend

Launch the Flask backend server:

```bash
python api.py
```

The API server runs at `http://127.0.0.1:5000`.

---

## 📡 REST API Reference

| Endpoint | Method | Description | Example Query |
| :--- | :--- | :--- | :--- |
| `/api/health` | `GET` | Service status and total movie count | `http://127.0.0.1:5000/api/health` |
| `/api/movies` | `GET` | List all available movie titles | `http://127.0.0.1:5000/api/movies` |
| `/api/search` | `GET` | Search movies by title, cast, or genre | `http://127.0.0.1:5000/api/search?q=Aamir&limit=5` |
| `/api/movie/<title>` | `GET` | Get full metadata for a specific movie | `http://127.0.0.1:5000/api/movie/3%20Idiots` |
| `/api/recommend` | `GET` | Get top N recommendations for a movie | `http://127.0.0.1:5000/api/recommend?title=3%20Idiots&n=5` |

---

## 🧠 Recommendation Algorithm

### Step 1 — Text Profile Construction
For each movie, plot `story`, `summary`, `tagline`, and `actors` are combined into a single normalized text representation. Scraped placeholder strings like `"add a plot »"` are automatically stripped out so they never distort vector calculations.

### Step 2 — TF-IDF Vectorization
`TfidfVectorizer` (unigrams + bigrams, English stop-words removed, top 10,000 features) transforms the text profiles into sparse numerical feature vectors:
$$\text{TF-IDF}(t, d, D) = \text{TF}(t, d) \times \text{IDF}(t, D)$$

### Step 3 — Cosine Similarity
Cosine similarity measures the angle between movie feature vectors:
$$\text{Cosine Similarity}(A, B) = \frac{A \cdot B}{\|A\| \|B\|}$$

### Step 4 — Multi-Signal Scoring Blend
The final score combines text content, genre Jaccard overlap, and normalized IMDb rating:
$$\text{Final Score} = (0.55 \times \text{Content Similarity}) + (0.25 \times \text{Genre Jaccard Similarity}) + (0.20 \times \text{IMDb Rating Score})$$

---

## 🧪 Automated Testing

Run the comprehensive unit and integration test suite:

```bash
python test_system.py
```

Tests verify:
- Portable relative dataset loading
- Recommendation calculations & selected movie exclusion
- Output dictionary fields (`poster_path`, `actors`, `runtime`, etc.)
- All 5 Flask REST API endpoints and error response codes

---

## 🎓 Viva / Presentation Q&A Notes

- **Why content-based filtering instead of collaborative filtering?** Collaborative filtering requires user rating histories. Content-based filtering allows instant recommendations based purely on movie metadata without user cold-start issues.
- **Why TF-IDF instead of simple word counts?** TF-IDF penalizes generic words that appear across many movies (e.g. "story", "life") and highlights distinctive plot and cast terms.
- **Why Cosine Similarity?** Cosine similarity evaluates the vector direction rather than magnitude, ensuring short taglines and long plot summaries are compared fairly.
- **How are missing values handled?** Missing ratings are displayed as "N/A" on the UI and treated as 0 in rating scores to prevent numerical errors; missing posters render SVG fallback images.
