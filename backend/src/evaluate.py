import numpy as np
from project.backend.src.popularity import load_purchases, top_ids


def evaluate(recommend, truth, k=10):
    """recommend(customer_id) returns a list of article IDs, best first."""
    actual = truth.groupby("customer_id")["article_id"].apply(set)
    precision, recall, ap, ndcg = [], [], [], []

    for customer, bought in actual.items():
        recs = recommend(customer)[:k]
        hits = 0
        precision_sum = 0.0
        dcg = 0.0

        for rank, article in enumerate(recs, start=1):
            if article in bought:
                hits += 1
                precision_sum += hits / rank
                dcg += 1 / np.log2(rank + 1)

        best = min(len(bought), k)
        ideal = sum(1 / np.log2(r + 1) for r in range(1, best + 1))

        precision.append(hits / k)
        recall.append(hits / len(bought))
        ap.append(precision_sum / best)
        ndcg.append(dcg / ideal)

    return {
        f"Precision@{k}": np.mean(precision),
        f"Recall@{k}": np.mean(recall),
        f"MAP@{k}": np.mean(ap),
        f"NDCG@{k}": np.mean(ndcg),
    }


if __name__ == "__main__":
    train = load_purchases("data/train.csv")
    valid = load_purchases("data/valid.csv")

    popular = list(top_ids(train, 10).index)
    scores = evaluate(lambda customer: popular, valid)

    print("Popularity baseline")
    for name, value in scores.items():
        print(f"{name}: {value:.4f}")