import sys
import unittest
import numpy as np
import pandas as pd

from recommend import (
    recommend_movies,
    get_movie_details,
    search_movies,
    df,
    DATA_PATH
)
from api import app

class TestMovieRecommendationSystem(unittest.TestCase):

    # =========================================================
    # DATASET TESTS
    # =========================================================

    def test_dataset_loading(self):
        """Verify dataset loads portably and required columns exist."""
        self.assertIsNotNone(df)
        self.assertGreater(len(df), 4000)
        self.assertIn("title", df.columns)
        self.assertIn("rating_clean", df.columns)
        self.assertIn("year", df.columns)
        self.assertIn("runtime_clean", df.columns)
        self.assertIn("actors_display", df.columns)

    # =========================================================
    # RECOMMENDATION ENGINE TESTS
    # =========================================================

    def test_recommendation_valid_movie(self):
        """Test recommendations for a known movie ('3 Idiots')."""
        recs = recommend_movies("3 Idiots", number_of_movies=5)
        self.assertIsNotNone(recs)
        self.assertEqual(len(recs), 5)

        # Ensure selected movie itself is NOT in recommendations
        titles = [m["title"].lower().strip() for m in recs]
        self.assertNotIn("3 idiots", titles)

        # Check required fields in recommendation dictionary
        first_rec = recs[0]
        required_fields = [
            "title", "year", "rating", "runtime", "genres", "actors",
            "story", "summary", "tagline", "poster_path",
            "similarity_score", "content_similarity", "genre_similarity"
        ]
        for field in required_fields:
            self.assertIn(field, first_rec)

    def test_recommendation_invalid_movie(self):
        """Test recommendations for non-existent movie returns None."""
        recs = recommend_movies("NonExistentMovie99999", number_of_movies=5)
        self.assertIsNone(recs)

    def test_recommendation_empty_input(self):
        """Test empty/invalid string input returns None."""
        self.assertIsNone(recommend_movies(""))
        self.assertIsNone(recommend_movies(None))

    def test_get_movie_details(self):
        """Test retrieving details for a movie."""
        details = get_movie_details("3 Idiots")
        self.assertIsNotNone(details)
        self.assertEqual(details["title"], "3 Idiots")
        self.assertIn("genres", details)
        self.assertIn("actors", details)

    def test_search_movies(self):
        """Test searching movies by query."""
        results = search_movies("3 Idiots", limit=5)
        self.assertGreater(len(results), 0)
        self.assertTrue(any("3 Idiots" in r["title"] for r in results))

    # =========================================================
    # FLASK REST API ENDPOINT TESTS
    # =========================================================

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_api_health(self):
        """Test /api/health endpoint."""
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["status"], "ok")
        self.assertGreater(data["total_movies"], 4000)

    def test_api_movies(self):
        """Test /api/movies endpoint."""
        res = self.client.get("/api/movies")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("movies", data)
        self.assertGreater(data["count"], 4000)

    def test_api_search(self):
        """Test /api/search?q=Aamir endpoint."""
        res = self.client.get("/api/search?q=Aamir&limit=5")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(len(data["results"]), 5)

    def test_api_movie_details(self):
        """Test /api/movie/<title> endpoint."""
        res = self.client.get("/api/movie/3%20Idiots")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["title"], "3 Idiots")

    def test_api_recommend_valid(self):
        """Test /api/recommend?title=3%20Idiots&n=5 endpoint."""
        res = self.client.get("/api/recommend?title=3%20Idiots&n=5")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("selected_movie", data)
        self.assertIn("recommendations", data)
        self.assertEqual(len(data["recommendations"]), 5)

    def test_api_recommend_invalid(self):
        """Test /api/recommend with non-existent movie title."""
        res = self.client.get("/api/recommend?title=InvalidMovieName9999")
        self.assertEqual(res.status_code, 404)
        data = res.get_json()
        self.assertIn("error", data)

    def test_api_recommend_missing_param(self):
        """Test /api/recommend without title parameter."""
        res = self.client.get("/api/recommend")
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertIn("error", data)

if __name__ == "__main__":
    unittest.main()
