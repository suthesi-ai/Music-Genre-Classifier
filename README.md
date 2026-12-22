# 🎵 Music Genre Classifier

An end-to-end Machine Learning web application built with **Flask**, **Librosa**, and **Scikit-Learn** that automatically classifies audio files into 10 distinct music genres using a **Random Forest Classifier**.

---

## 🌟 Key Features

* **Audio Feature Extraction**: Extracts 70 audio features (20 MFCCs, 12 Chroma features, RMS, Zero Crossing Rate, Spectral Centroid, Bandwidth, and Spectral Rolloff) using `librosa`.
* **Random Forest Model**: Trained on audio features to accurately predict genres.
* **Interactive Web Interface**: Clean web UI built with Flask to upload `.wav` audio files and view predictions.
* **Top-3 Predictions**: Displays the primary predicted genre along with confidence scores for the top 3 matching genres.

---

## 📊 Dataset & Class Distribution

The model is trained on the standard **GTZAN Music Genre Dataset**, containing 1,000 audio tracks (30 seconds each) evenly split across 10 genres:

| Genre | Total Samples | Train Samples (80%) | Test Samples (20%) |
| :--- | :---: | :---: | :---: |
| **Blues** | 100 | 80 | 20 |
| **Classical** | 100 | 80 | 20 |
| **Country** | 100 | 80 | 20 |
| **Disco** | 100 | 80 | 20 |
| **Hip-Hop** | 100 | 80 | 20 |
| **Jazz** | 100 | 80 | 20 |
| **Metal** | 100 | 80 | 20 |
| **Pop** | 100 | 80 | 20 |
| **Reggae** | 100 | 80 | 20 |
| **Rock** | 100 | 80 | 20 |
| **Total** | **999** | **799** | **200** |

> *Note: 1 corrupted file was omitted during feature extraction, resulting in 999 usable tracks.*

---

## 📈 Model Performance

* **Overall Test Accuracy**: ~68.5%
* **Top Performing Genres**: Classical (95% recall), Metal (85%), Jazz (85%), Pop (80%).

---

## 🚀 How to Run Locally

### 1. Prerequisites
Ensure you have Python 3.9+ installed.

### 2. Install Dependencies
```bash
pip install flask pandas numpy librosa scikit-learn joblib
```

### 3. Start the app on Windows
Double-click [`Start Music Genre Classifier.bat`](Start%20Music%20Genre%20Classifier.bat) to start Flask and open the app in your browser. The launcher uses the project's `.venv` Python environment.

## Static GitHub Pages Showcase

The polished static dashboard is in [`docs/`](docs/). Configure GitHub Pages to deploy from the `main` branch and `/docs` folder. This keeps the published website separate from the Flask server, trained model, and dataset. The audio player previews local WAV files; live classification remains unavailable until a separately hosted Flask API is configured in `docs/assets/dashboard.js`.
