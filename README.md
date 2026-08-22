# 🎬 Indian Movie Recommendation System

A content-based movie recommendation system built using Python, Pandas, Scikit-learn, and Streamlit.

## 📌 Project Overview

This project recommends Indian movies similar to a movie selected by the user.

The recommendation system analyzes movie information such as:

- 🎭 Genre
- 📖 Story
- 📝 Summary
- 🏷️ Tagline
- 👥 Actors
- 📅 Year of Release
- ⭐ IMDb Rating

It uses Natural Language Processing and Cosine Similarity to identify movies with similar characteristics.

## 🚀 Features

- 🇮🇳 Focused on Indian/Bollywood movies
- 🎬 Select a movie from the dataset
- 🔎 Get similar movie recommendations
- ⭐ Display IMDb ratings
- 🔥 Show similarity scores
- 🎚️ Choose the number of recommendations
- 🌐 Interactive Streamlit web interface

## 🛠️ Technologies Used

- Python
- Pandas
- NumPy
- Scikit-learn
- Streamlit
- TF-IDF Vectorization
- Cosine Similarity

## 📂 Project Structure

```text
Movie Recommendation System/
│
├── app.py
├── recommend.py
├── requirements.txt
├── README.md
│
└── Data/
    └── movies.csv