import streamlit as st
import pandas as pd
from recommend import recommend_movies, df


# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="Movie Recommendation System",
    page_icon="🎬",
    layout="wide"
)


# -----------------------------
# Custom CSS
# -----------------------------
st.markdown(
    """
    <style>
    .main-title {
        font-size: 42px;
        font-weight: bold;
        text-align: center;
        margin-bottom: 10px;
    }

    .subtitle {
        text-align: center;
        font-size: 18px;
        margin-bottom: 30px;
    }

    .movie-card {
        padding: 15px;
        border-radius: 12px;
        border: 1px solid #ddd;
        margin-bottom: 15px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# -----------------------------
# Header
# -----------------------------
st.markdown(
    '<div class="main-title">🎬 Movie Recommendation System</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Discover movies similar to your favorite Indian movies'
    '</div>',
    unsafe_allow_html=True
)


# -----------------------------
# Movie Selection
# -----------------------------
movie_titles = sorted(
    df["title"].dropna().unique().tolist()
)

selected_movie = st.selectbox(
    "🔍 Select a Movie",
    movie_titles
)


# -----------------------------
# Number of Recommendations
# -----------------------------
number_of_movies = st.slider(
    "Number of Recommendations",
    min_value=3,
    max_value=10,
    value=5
)


# -----------------------------
# Recommend Button
# -----------------------------
if st.button("🎯 Recommend Movies"):

    recommendations = recommend_movies(
        selected_movie,
        number_of_movies
    )

    if recommendations is None:

        st.error(
            "Sorry! Movie not found in the dataset."
        )

    else:

        st.success(
            f"Movies similar to **{selected_movie}**"
        )

        # Display recommendations
        for i, movie in enumerate(
            recommendations,
            start=1
        ):

            st.markdown(
                f"""
                <div class="movie-card">
                    <h3>#{i} {movie['title']}</h3>
                    <p>
                        🎭 <b>Genre:</b> {movie['genres']}
                    </p>
                    <p>
                        📅 <b>Year:</b> {movie['year']}
                    </p>
                    <p>
                        ⭐ <b>IMDb Rating:</b> {movie['rating']}
                    </p>
                    <p>
                        🔥 <b>Similarity Score:</b>
                        {movie['similarity_score']}
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )


# -----------------------------
# Footer
# -----------------------------
st.markdown("---")

st.markdown(
    """
    <div style="text-align:center;">
        <p>🇮🇳 Indian Movie Recommendation System</p>
        <p>Built with Python • Pandas • Scikit-learn • Streamlit</p>
    </div>
    """,
    unsafe_allow_html=True
)