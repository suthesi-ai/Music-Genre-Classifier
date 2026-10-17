from pathlib import Path
from tempfile import TemporaryDirectory

import joblib
import pandas as pd
from flask import Flask, render_template, request

from extract_features import extract_features


BASE_DIR = Path(__file__).resolve().parent

app = Flask(__name__)

# Maximum upload size: 20 MB
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

bundle = joblib.load(BASE_DIR / "genre_model.joblib")
model = bundle["model"]
feature_columns = bundle["feature_columns"]


@app.route("/", methods=["GET", "POST"])
def index():
    prediction = None
    error = None
    top_genres = []

    if request.method == "POST":
        audio = request.files.get("audio")

        if audio is None or not audio.filename:
            error = "Please select an audio file."

        elif Path(audio.filename).suffix.lower() != ".wav":
            error = "Please upload a WAV file."

        else:
            try:
                # Each upload gets its own temporary folder.
                # The file is deleted after processing.
                with TemporaryDirectory() as temp_dir:
                    audio_path = Path(temp_dir) / "upload.wav"
                    audio.save(audio_path)

                    features = extract_features(audio_path)

                    X_new = pd.DataFrame(
                        [features]
                    )[feature_columns]

                    probabilities = model.predict_proba(X_new)[0]

                    top_indices = probabilities.argsort()[::-1][:3]

                    top_genres = [
                        {
                           "genre": str(model.classes_[i]).title(),
                           "score": round(float(probabilities[i]) * 100, 1),
                        }
                        for i in top_indices
                    ]

                    prediction = top_genres[0]["genre"]


            except Exception:
                app.logger.exception("Audio prediction failed")
                error = (
                    "Could not process this audio. "
                    "Upload a readable, non-silent WAV file "
                    "at least 1 second long."
                )

    return render_template(
    "index.html",
    prediction=prediction,
    error=error,
    top_genres=top_genres,
)


@app.errorhandler(413)
def file_too_large(error):
    return render_template(
        "index.html",
        prediction=None,
        error="File is too large. Upload a file under 20 MB.",
    ), 413


if __name__ == "__main__":
    app.run(debug=True)