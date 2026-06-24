import pandas as pd
import numpy as np

INPUT_FILE = "operational_trainnumber_weights.csv"
OUTPUT_FILE = "operational_trainnumber_weights_real.csv"

# Weight values: 10, 1, 1/2, 1/3, ..., 1/12
values = [10.0, 1.0] + [round(1 / d, 6) for d in range(2, 13)]

# Probabilities halve each step: 50%, 25%, 12.5%, ...
# Last bucket gets the remainder so they sum to exactly 1.0
raw_probs = [0.5 ** (i + 1) for i in range(len(values))]
total = sum(raw_probs)
probs = [p / total for p in raw_probs]   # normalise to 1.0

df = pd.read_csv(INPUT_FILE)
rng = np.random.default_rng(seed=42)

df["rating"] = rng.choice(values, size=len(df), p=probs)

df.to_csv(OUTPUT_FILE, index=False)

# Print distribution summary
counts = df["rating"].value_counts().sort_index(ascending=False)
print(f"Written {len(df)} rows to {OUTPUT_FILE}\n")
print("Rating distribution:")
for val, cnt in counts.items():
    print(f"  {val:>10.6f}  →  {cnt:>5} rows  ({cnt / len(df) * 100:.1f}%)")
