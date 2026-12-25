
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel


# Get backend project directory
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Load cleaned product dataset
DATA_FILE = DATA_DIR / "articles_clean.csv"

if not DATA_FILE.exists():
    raise FileNotFoundError(
        f"Dataset not found: {DATA_FILE}\n"
        "Please check whether articles_clean.csv exists in backend/data/"
    )

df = pd.read_csv(
    DATA_FILE,
    dtype={"article_id": str}
)

# Check required columns
required_columns = [
    "article_id",
    "content",
    "prod_name",
    "product_type_name",
    "colour_group_name"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing columns in articles_clean.csv: {missing_columns}"
    )


# Turn each product's text into numbers
vectorizer = TfidfVectorizer(
    stop_words="english",
    max_features=20000
)

matrix = vectorizer.fit_transform(
    df["content"].fillna("").astype(str)
)


# Look up a product's row number from its ID
row_of = pd.Series(
    df.index,
    index=df["article_id"]
)


def similar_items(article_id, k=10):

    if article_id not in row_of:
        return []

    row = row_of[article_id]

    scores = linear_kernel(
        matrix[row],
        matrix
    ).ravel()

    item = df.iloc[row]

    results = []

    seen_names = {item["prod_name"]}

    for i in scores.argsort()[::-1]:

        other = df.iloc[i]

        if other["prod_name"] in seen_names:
            continue

        seen_names.add(other["prod_name"])

        results.append({
            "article_id": other["article_id"],
            "name": other["prod_name"],
            "type": other["product_type_name"],
            "colour": other["colour_group_name"],
            "score": round(float(scores[i]), 3),
            "reason": f"Similar to {item['prod_name']}"
        })

        if len(results) == k:
            break

    return results


if __name__ == "__main__":

    print("Products like Strap top:")

    print(
        pd.DataFrame(
            similar_items("0108775015")
        )
    )
