from pathlib import Path

import librosa
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "dataset" / "genres_original"

ALLOWED_EXTENSIONS = {".wav", ".mp3", ".ogg", ".flac", ".m4a", ".mpeg", ".aac"}


def extract_features(audio_path):
  # Read up to 30 seconds as mono audio
  # Librosa automatically handles WAV, MP3, OGG, FLAC, M4A, etc.
  y, sr = librosa.load(audio_path, sr=22050, mono=True, duration=30)

  # Reject empty, very short or silent audio
  if len(y) < sr:
    raise ValueError("Audio is shorter than 1 second")

  if not np.isfinite(y).all():
    raise ValueError("Audio contains invalid values")

  if np.max(np.abs(y)) < 0.00001:
    raise ValueError("Audio is silent")

  features = {}

  # 20 MFCCs: mean and standard deviation for each
  mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=20)

  for i, values in enumerate(mfcc, start=1):
    features[f"mfcc_{i}_mean"] = float(np.mean(values))
    features[f"mfcc_{i}_std"] = float(np.std(values))

  # 12 chroma features
  chroma = librosa.feature.chroma_stft(y=y, sr=sr)

  for i, values in enumerate(chroma, start=1):
    features[f"chroma_{i}_mean"] = float(np.mean(values))
    features[f"chroma_{i}_std"] = float(np.std(values))

  # Additional sound features
  measurements = {
      "rms": librosa.feature.rms(y=y),
      "zero_crossing_rate": librosa.feature.zero_crossing_rate(y=y),
      "spectral_centroid": librosa.feature.spectral_centroid(y=y, sr=sr),
      "spectral_bandwidth": librosa.feature.spectral_bandwidth(y=y, sr=sr),
      "spectral_rolloff": librosa.feature.spectral_rolloff(y=y, sr=sr),
  }

  for name, values in measurements.items():
    features[f"{name}_mean"] = float(np.mean(values))
    features[f"{name}_std"] = float(np.std(values))

  if not np.isfinite(list(features.values())).all():
    raise ValueError("Extracted features contain invalid values")

  return features


def main():
  # Find all supported audio files recursively
  audio_files = sorted([
      file
      for file in DATASET_DIR.glob("*/*")
      if file.suffix.lower() in ALLOWED_EXTENSIONS
  ])

  if not audio_files:
    print("No supported audio files found. Check dataset/genres_original.")
    return

  rows = []
  errors = []

  print(f"Found {len(audio_files)} audio files.", flush=True)

  for number, audio_path in enumerate(audio_files, start=1):
    print(f"[{number}/{len(audio_files)}] {audio_path.name}", flush=True)

    try:
      features = extract_features(audio_path)

      # Metadata columns
      row = {
          "filename": audio_path.name,
          "genre": audio_path.parent.name,
          **features,
      }

      rows.append(row)

    except Exception as error:
      errors.append({
          "filename": audio_path.name,
          "error": str(error),
      })
      print(f"  Skipped: {error}", flush=True)

  # Save a record of skipped files
  pd.DataFrame(errors, columns=["filename", "error"]).to_csv(
      BASE_DIR / "extraction_errors.csv", index=False
  )

  if not rows:
    print("No features extracted. Check extraction_errors.csv.")
    return

  df = pd.DataFrame(rows)
  output_path = BASE_DIR / "features.csv"
  df.to_csv(output_path, index=False)

  print("\nFeature extraction completed!")
  print(f"Successful files: {len(rows)}")
  print(f"Skipped files: {len(errors)}")
  print(f"Saved to: {output_path}")

  print("\nFiles per genre:")
  print(df["genre"].value_counts().sort_index())


if __name__ == "__main__":
  main()