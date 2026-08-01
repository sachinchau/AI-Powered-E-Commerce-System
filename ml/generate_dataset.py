"""
Generate a synthetic training dataset for clothing size prediction.
Features: height (cm), weight (kg), chest (cm), waist (cm), gender (0=female, 1=male)
Target: size (S, M, L, XL)
"""
import csv
import random
import os

random.seed(42)

SIZE_RULES = {
    # (height_min, height_max, weight_min, weight_max, chest_min, chest_max, waist_min, waist_max)
    "S":  (150, 168, 45, 60, 78, 90, 60, 72),
    "M":  (160, 178, 55, 75, 86, 100, 68, 82),
    "L":  (168, 188, 68, 90, 95, 110, 78, 95),
    "XL": (175, 200, 82, 120, 105, 130, 88, 115),
}

def generate_row(size):
    r = SIZE_RULES[size]
    height = round(random.uniform(r[0], r[1]), 1)
    weight = round(random.uniform(r[2], r[3]), 1)
    chest = round(random.uniform(r[4], r[5]), 1)
    waist = round(random.uniform(r[6], r[7]), 1)
    gender = random.choice([0, 1])
    return [height, weight, chest, waist, gender, size]

def main():
    rows = []
    for size in ["S", "M", "L", "XL"]:
        for _ in range(125):  # 125 samples per size = 500 total
            rows.append(generate_row(size))

    random.shuffle(rows)

    output_path = os.path.join(os.path.dirname(__file__), "dataset.csv")
    with open(output_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["height", "weight", "chest", "waist", "gender", "size"])
        writer.writerows(rows)

    print(f"Generated {len(rows)} samples -> {output_path}")

if __name__ == "__main__":
    main()
