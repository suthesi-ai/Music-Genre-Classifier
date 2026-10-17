from pathlib import Path
import argparse

import joblib
import pandas as pd

from extract_features import extract_features


BASE_DIR = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(
        description="Predict the genre of a music audio file."
    )
    parser.add_argument("audio", help="Path to the audio file")
    args = parser.parse_args()

    audio_path = Path(args.audio)

    if not audio_path.is_file():
        print(f"Audio file not found: {audio_path}")
        return

    model_path = BASE_DIR / "genre_model.joblib"

    if not model_path.is_file():
        print("Model not found. Run train_model.py first.")
        return

    # Load our saved model and feature order
    bundle = joblib.load(model_path)
    model = bundle["model"]
    feature_columns = bundle["feature_columns"]

    print(f"Reading: {audio_path.name}", flush=True)

    try:
        # Reuse the SAME extraction function used for training
        features = extract_features(audio_path)

        # Match training column names and order exactly
        X_new = pd.DataFrame([features])[feature_columns]

        prediction = model.predict(X_new)[0]

        print("\n---------------------------")
        print(f"Predicted genre: {prediction.upper()}")
        print("---------------------------")

    except Exception as error:
        print(f"Prediction failed: {error}")


if __name__ == "__main__":
    main()