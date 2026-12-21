from pathlib import Path
from tempfile import TemporaryDirectory
import threading
import webbrowser

import joblib
import pandas as pd
from flask import Flask, render_template, request

from extract_features import extract_features


BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

bundle = joblib.load(BASE_DIR / "genre_model.joblib")
model = bundle["model"]
feature_columns = bundle["feature_columns"]
GENRES = [str(genre).title().replace("Hiphop", "Hip-Hop") for genre in model.classes_]


@app.get("/")
def home():
    return render_template("home.html", genres=GENRES)


@app.route("/predict", methods=["GET", "POST"])
def predict():
    prediction = None
    error = None
    top_genres = []

    if request.method == "POST":
        audio = request.files.get("audio")
        if audio is None or not audio.filename:
            error = "Choose a WAV file to continue."
        elif Path(audio.filename).suffix.lower() != ".wav":
            error = "Please upload a WAV file."
        else:
            try:
                with TemporaryDirectory() as temp_dir:
                    audio_path = Path(temp_dir) / "upload.wav"
                    audio.save(audio_path)
                    features = extract_features(audio_path)
                    X_new = pd.DataFrame([features])[feature_columns]
                    probabilities = model.predict_proba(X_new)[0]
                    top_indices = probabilities.argsort()[::-1][:3]
                    top_genres = [
                        {
                            "genre": str(model.classes_[i]).title().replace("Hiphop", "Hip-Hop"),
                            "score": round(float(probabilities[i]) * 100, 1),
                        }
                        for i in top_indices
                    ]
                    prediction = top_genres[0]["genre"]
            except Exception:
                app.logger.exception("Audio prediction failed")
                error = (
                    "Could not process this audio. Upload a readable, non-silent WAV "
                    "file at least 1 second long."
                )

    return render_template(
        "predict.html", genres=GENRES, prediction=prediction,
        error=error, top_genres=top_genres,
    )


@app.get("/profile")
def profile():
    return render_template("profile.html", genres=GENRES)


@app.get("/about")
def about():
    return render_template("about.html", genres=GENRES)


@app.errorhandler(413)
def file_too_large(_error):
    return render_template(
        "predict.html", genres=GENRES, prediction=None, top_genres=[],
        error="File is too large. Upload a WAV file under 20 MB.",
    ), 413


if __name__ == "__main__":
    url = "http://m-g-c.localhost:5001"
    print(f"Music Genre Classifier is starting at: {url}", flush=True)
    # Open after Flask has had a moment to bind the local port.
    threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    app.run(host="127.0.0.1", port=5001, debug=False)
