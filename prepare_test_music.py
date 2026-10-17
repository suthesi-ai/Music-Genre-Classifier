from pathlib import Path
import shutil
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "dataset" / "genres_original"
OUTPUT_DIR = BASE_DIR / "test_samples"

OUTPUT_DIR.mkdir(exist_ok=True)

# Use only files reserved for testing
df = pd.read_csv(BASE_DIR / "data_split.csv")
test_files = df[df["split"] == "test"]

# Pick one clip from each genre
samples = test_files.groupby("genre", group_keys=False).sample(
    n=1,
    random_state=42
)

for _, row in samples.iterrows():
    source = DATASET_DIR / row["genre"] / row["filename"]
    destination = OUTPUT_DIR / row["filename"]

    if source.is_file():
        shutil.copy2(source, destination)
        print(f"Expected: {row['genre']:10} | File: {destination.name}")
    else:
        print(f"Missing file: {source}")

print(f"\nTest music folder: {OUTPUT_DIR}")