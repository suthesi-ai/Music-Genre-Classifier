from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    ConfusionMatrixDisplay,
)


BASE_DIR = Path(__file__).resolve().parent


def main():
    # 1. Read extracted features
    df = pd.read_csv(BASE_DIR / "features.csv")

    # Input: numerical audio features only
    X = df.drop(columns=["filename", "genre"])

    # Target: correct music genre
    y = df["genre"]

    if not np.isfinite(X.to_numpy(dtype=float)).all():
        raise ValueError("Features contain missing or invalid values.")

    # 2. Split into training and testing data
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )

    print(f"Total audio files: {len(df)}")
    print(f"Features per file: {X.shape[1]}")
    print(f"Training files: {len(X_train)}")
    print(f"Testing files: {len(X_test)}")

    # Record which files belong to each split
    split_details = df[["filename", "genre"]].copy()
    split_details["split"] = "train"
    split_details.loc[X_test.index, "split"] = "test"
    split_details.to_csv(BASE_DIR / "data_split.csv", index=False)

    # 3. Create and train the model
    model = RandomForestClassifier(
        n_estimators=300,
        random_state=42,
        n_jobs=-1,
    )

    print("\nTraining started...", flush=True)
    model.fit(X_train, y_train)
    print("Training completed!")

    # 4. Evaluate on held-out test files
    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    report = classification_report(
        y_test,
        predictions,
        zero_division=0,
    )

    print(f"\nTest accuracy: {accuracy * 100:.2f}%")
    print("\nClassification report:")
    print(report)

    # 5. Save the model and the exact feature order
    model_bundle = {
        "model": model,
        "feature_columns": X.columns.tolist(),
        "sample_rate": 22050,
        "duration_seconds": 30,
        "feature_version": 1,
    }

    joblib.dump(
        model_bundle,
        BASE_DIR / "genre_model.joblib",
    )

    # 6. Save evaluation report
    report_text = (
        f"Training files: {len(X_train)}\n"
        f"Testing files: {len(X_test)}\n"
        f"Test accuracy: {accuracy:.4f}\n\n"
        f"{report}"
    )

    (BASE_DIR / "model_report.txt").write_text(
        report_text,
        encoding="utf-8",
    )

    # 7. Save confusion matrix image
    fig, ax = plt.subplots(figsize=(10, 8))

    ConfusionMatrixDisplay.from_predictions(
        y_test,
        predictions,
        labels=model.classes_,
        cmap="Blues",
        xticks_rotation=45,
        ax=ax,
        colorbar=False,
    )

    ax.set_title("Music Genre Classifier — Test Results")
    fig.tight_layout()
    fig.savefig(BASE_DIR / "confusion_matrix.png", dpi=150)
    plt.close(fig)

    print("\nSaved:")
    print("  genre_model.joblib")
    print("  model_report.txt")
    print("  confusion_matrix.png")
    print("  data_split.csv")


if __name__ == "__main__":
    main()