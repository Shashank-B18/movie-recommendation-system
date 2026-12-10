# 🎬 NextWatch — Movie Recommendation System

**NextWatch** is a full-stack movie discovery and recommendation web app with a streaming-style dark UI. It combines a **TF-IDF content-based recommendation engine** with live **TMDB metadata and genre-based fallback**, served through a FastAPI backend and a custom-styled Streamlit frontend.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)

---

## 🚀 Live Demo

* **Web App:** [Open NextWatch](https://movie-recommendation-systemx.streamlit.app)
* **Backend API Docs:** [FastAPI Swagger UI](https://movie-recommendation-system-wjoc.onrender.com/docs)

> *Note: Hosted on free tiers—if the app is idle, the first load can take 30–50 seconds while the backend wakes up.*

---

## 📸 Preview

![NextWatch Home UI](assestimg/preview.png)

---

## ✨ Features

- **Streaming-Style UI:** Deep-navy interface with a full-bleed `#1 Trending` hero banner, horizontal scrollable movie rails, and directly clickable poster cards.
- **Live Category Feeds:** Browse **Trending Now**, **Popular**, **Top Rated**, **Now Playing**, and **Coming Soon** movies.
- **Instant Search:** Search across TMDB titles with instant keyword-matched grid results.
- **Rich Movie Details:** Full-backdrop hero view displaying release date, genre chips, poster, and plot overview.
- **Hybrid Recommendations:**
  - **Content-Based (TF-IDF):** Computes plot/metadata cosine similarity using pre-trained TF-IDF matrices.
  - **Genre Fallback:** Automatically fetches live genre-matched movies from TMDB so even brand-new releases always return relevant picks.

---

## 🛠️ Tech Stack

- **Frontend:** Streamlit, Custom HTML/CSS
- **Backend:** FastAPI, Requests
- **Machine Learning:** Pandas, Scikit-learn (TF-IDF Vectorizer & Cosine Similarity)
- **Data & Posters:** TMDB API + `movies_metadata.csv`
- **Deployment:** Render (Backend API) & Streamlit Community Cloud (Frontend)

---

## 📁 Project Structure

```text
MovieRecommendation/
├── assets/
│   └── preview.jpg          # App screenshot for README
├── app.py                   # Streamlit frontend UI
├── main.py                  # FastAPI backend & recommendation endpoints
├── movies.ipynb             # Data preprocessing & TF-IDF model generation
├── movies_metadata.csv      # Raw movie metadata dataset
├── df.pkl                   # Processed movie DataFrame
├── indices.pkl              # Title-to-index lookup map
├── tfidf.pkl                # Fitted TF-IDF vectorizer
├── tfidf_matrix.pkl         # Precomputed TF-IDF feature matrix
├── requirements.txt         # Python dependencies
├── .gitignore               # Ignores .env, .venv, __pycache__, etc.
└── README.md