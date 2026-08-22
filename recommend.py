import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# --------------------------------
# 1. Load Dataset
# --------------------------------
DATA_PATH = "Data/movies.csv"

df = pd.read_csv(DATA_PATH)


# --------------------------------
# 2. Clean Movie Titles
# --------------------------------
df["title"] = df["title_x"].fillna("").astype(str).str.strip()


# --------------------------------
# 3. Fill Missing Values
# --------------------------------
feature_columns = [
    "genres",
    "story",
    "summary",
    "tagline",
    "actors"
]

for column in feature_columns:
    df[column] = df[column].fillna("").astype(str)


# --------------------------------
# 4. Create Weighted Features
# --------------------------------
# Genres and story are given more importance.
df["combined_features"] = (
    (df["genres"] + " ") * 3
    + (df["story"] + " ") * 2
    + (df["summary"] + " ") * 2
    + (df["actors"] + " ")
    + (df["tagline"] + " ")
)


# --------------------------------
# 5. TF-IDF
# --------------------------------
tfidf = TfidfVectorizer(
    stop_words="english",
    max_features=15000,
    ngram_range=(1, 2)
)

tfidf_matrix = tfidf.fit_transform(
    df["combined_features"]
)


# --------------------------------
# 6. Cosine Similarity
# --------------------------------
cosine_sim = cosine_similarity(tfidf_matrix)


# --------------------------------
# 7. Recommendation Function
# --------------------------------
def recommend_movies(
    movie_title,
    number_of_recommendations=5
):

    matches = df[
        df["title"].str.lower() == movie_title.lower()
    ]

    if matches.empty:
        return None

    movie_index = matches.index[0]

    selected_movie = df.iloc[movie_index]

    selected_genres = set(
        str(selected_movie["genres"])
        .lower()
        .replace("|", ",")
        .split(",")
    )

    similarity_scores = list(
        enumerate(cosine_sim[movie_index])
    )

    recommendations = []

    for index, similarity in similarity_scores:

        # Don't recommend the selected movie
        if index == movie_index:
            continue

        movie = df.iloc[index]

        # --------------------------------
        # Genre Similarity Boost
        # --------------------------------
        movie_genres = set(
            str(movie["genres"])
            .lower()
            .replace("|", ",")
            .split(",")
        )

        common_genres = (
            selected_genres & movie_genres
        )

        if len(selected_genres) > 0:
            genre_score = (
                len(common_genres)
                / len(selected_genres)
            )
        else:
            genre_score = 0

        # --------------------------------
        # IMDb Rating
        # --------------------------------
        rating = movie["imdb_rating"]

        if pd.isna(rating):
            rating = 0

        try:
            rating = float(rating)
        except:
            rating = 0

        rating_score = rating / 10

        # --------------------------------
        # Final Recommendation Score
        # --------------------------------
        final_score = (
            similarity * 0.75
            + genre_score * 0.15
            + rating_score * 0.10
        )

        recommendations.append(
            (
                index,
                final_score
            )
        )

    # --------------------------------
    # Sort Recommendations
    # --------------------------------
    recommendations.sort(
        key=lambda x: x[1],
        reverse=True
    )

    # --------------------------------
    # Create Result
    # --------------------------------
    result = []

    for index, score in recommendations[
        :number_of_recommendations
    ]:

        movie = df.iloc[index]

        rating = movie["imdb_rating"]

        if pd.isna(rating):
            rating = "N/A"

        result.append({
            "title": movie["title"],
            "genres": movie["genres"],
            "year": movie["year_of_release"],
            "rating": rating,
            "similarity_score": round(score, 3)
        })

    return result


# --------------------------------
# 8. Test the System
# --------------------------------
if __name__ == "__main__":

    movie = "3 Idiots"

    recommendations = recommend_movies(
        movie,
        5
    )

    if recommendations is None:

        print(
            f"Movie '{movie}' not found."
        )

    else:

        print(
            f"\nRecommendations for: "
            f"{movie}\n"
        )

        for i, recommendation in enumerate(
            recommendations,
            start=1
        ):

            print(
                f"{i}. "
                f"{recommendation['title']} "
                f"({recommendation['year']})"
            )

            print(
                f"   Genre: "
                f"{recommendation['genres']}"
            )

            print(
                f"   IMDb Rating: "
                f"{recommendation['rating']}"
            )

            print(
                f"   Recommendation Score: "
                f"{recommendation['similarity_score']}"
            )

            print()