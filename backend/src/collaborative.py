import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"   # stops a speed warning

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from implicit.als import AlternatingLeastSquares

from project.backend.src.popularity import load_purchases, top_ids
from project.backend.src.evaluate import evaluate


def train_als(purchases):
    customers = pd.Categorical(purchases["customer_id"])
    items = pd.Categorical(purchases["article_id"])

    # rows = customers, columns = products, value = times bought
    matrix = csr_matrix(
        (np.ones(len(purchases), dtype=np.float32), (customers.codes, items.codes)),
        shape=(len(customers.categories), len(items.categories)),
    )

    model = AlternatingLeastSquares(factors=64, regularization=0.1,
                                    iterations=15, random_state=42)
    model.fit(matrix * 20)   # 20 = how much to trust each purchase
    return model, matrix, customers.categories, items.categories


def recommend_many(model, matrix, customers, items, wanted, k=10):
    """Returns {customer_id: [article_id, ...]} for customers seen in training."""
    rows = customers.get_indexer(wanted)
    rows = rows[rows >= 0]   # -1 means a new customer
    ids, _ = model.recommend(rows, matrix[rows], N=k,
                             filter_already_liked_items=False)
    return {customers[r]: [items[i] for i in row_ids]
            for r, row_ids in zip(rows, ids)}


if __name__ == "__main__":
    train = load_purchases("data/train.csv")
    valid = load_purchases("data/valid.csv")

    model, matrix, customers, items = train_als(train)
    recs = recommend_many(model, matrix, customers, items,
                          valid["customer_id"].unique())
    popular = list(top_ids(train, 10).index)

    # New customers get popular products
    scores = evaluate(lambda c: recs.get(c, popular), valid)

    print("Collaborative filtering")
    for name, value in scores.items():
        print(f"{name}: {value:.4f}")