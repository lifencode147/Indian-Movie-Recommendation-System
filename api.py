import sys
from flask import Flask, request, jsonify
from flask_cors import CORS

try:
    from recommend import (
        recommend_movies,
        get_movie_details,
        search_movies,
        df,
        movie_records
    )
except Exception as e:
    print(f"Error initializing recommendation engine: {e}", file=sys.stderr)
    raise e

app = Flask(__name__)
CORS(app)

# =========================================================
# HEALTH CHECK
# =========================================================

@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "ok",
        "service": "Movie Recommendation System API",
        "total_movies": len(df)
    }), 200

# =========================================================
# GET ALL MOVIES / SEARCH
# =========================================================

@app.route("/api/movies", methods=["GET"])
def get_all_movies():
    titles = [m["title"] for m in movie_records]
    return jsonify({
        "count": len(titles),
        "movies": titles
    }), 200

@app.route("/api/search", methods=["GET"])
def search():
    query = request.args.get("q", "").strip()
    try:
        limit = int(request.args.get("limit", 10))
    except ValueError:
        limit = 10

    results = search_movies(query, limit=limit)
    return jsonify({
        "query": query,
        "count": len(results),
        "results": results
    }), 200

# =========================================================
# GET MOVIE DETAILS
# =========================================================

@app.route("/api/movie", methods=["GET"])
@app.route("/api/movie/<path:title>", methods=["GET"])
def movie_details(title=None):
    if not title:
        title = request.args.get("title", "").strip()
    
    if not title:
        return jsonify({
            "error": "Bad Request",
            "message": "Movie title parameter 'title' is required."
        }), 400

    details = get_movie_details(title)
    if details is None:
        return jsonify({
            "error": "Not Found",
            "message": f"Movie '{title}' was not found in dataset."
        }), 404

    return jsonify(details), 200

# =========================================================
# GET RECOMMENDATIONS
# =========================================================

@app.route("/api/recommend", methods=["GET"])
def recommend():
    title = request.args.get("title", "").strip()
    if not title:
        return jsonify({
            "error": "Bad Request",
            "message": "Query parameter 'title' is required."
        }), 400

    try:
        n = int(request.args.get("n", 5))
        n = max(1, min(n, 20))
    except ValueError:
        n = 5

    try:
        min_rating = float(request.args.get("min_rating", 0.0))
        min_rating = max(0.0, min(min_rating, 10.0))
    except ValueError:
        min_rating = 0.0

    preferred_genre = request.args.get("preferred_genre", "All Genres").strip()

    movie_info = get_movie_details(title)
    if movie_info is None:
        return jsonify({
            "error": "Not Found",
            "message": f"Movie '{title}' was not found in dataset."
        }), 404

    recommendations = recommend_movies(
        selected_movie=title,
        number_of_movies=n,
        min_rating=min_rating,
        preferred_genre=preferred_genre
    )

    if recommendations is None:
        return jsonify({
            "error": "Not Found",
            "message": f"Movie '{title}' was not found in dataset."
        }), 404

    return jsonify({
        "selected_movie": movie_info,
        "recommendations_count": len(recommendations),
        "recommendations": recommendations
    }), 200

# =========================================================
# GLOBAL ERROR HANDLERS
# =========================================================

@app.errorhandler(404)
def not_found(e):
    return jsonify({
        "error": "Not Found",
        "message": "The requested endpoint does not exist."
    }), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({
        "error": "Internal Server Error",
        "message": "An unexpected error occurred on the server."
    }), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
