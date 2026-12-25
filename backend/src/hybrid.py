import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import numpy as np
from sklearn.preprocessing import normalize

from project.backend.src.content import matrix as text_matrix, row_of
from project.backend.src.popularity import load_purchases, top_ids, info
from project.backend.src.collaborative import train_als
from project.backend.src.evaluate import evaluate


def scale(x):
    spread = x.max() - x.min()
    return (x - x.min()) / spread if spread > 0 else np.zeros(len(x))


class HybridRecommender:
    def __init__(self, purchases, alpha=0.4):
        self.alpha = alpha
        self.model, self.matrix, self.customers, self.items = train_als(purchases)
        self.popular = list(top_ids(purchases, 50).index)

        # Each customer's 10 latest products
        latest = (purchases.sort_values("t_dat", ascending=False)
                  .drop_duplicates(["customer_id", "article_id"])
                  .groupby("customer_id").head(10))
        self.history = latest.groupby("customer_id")["article_id"].agg(list).to_dict()

    def signals(self, wanted):
        """Candidate products and their two scores, for known customers."""
        rows = self.customers.get_indexer(wanted)
        rows = rows[rows >= 0]
        if len(rows) == 0:
            return {}
        ids, scores = self.model.recommend(rows, self.matrix[rows], N=100,
                                           filter_already_liked_items=False)
        out = {}
        for row, item_ids, item_scores in zip(rows, ids, scores):
            customer = self.customers[row]
            cf = dict(zip(self.items[item_ids], item_scores))
            candidates = list(dict.fromkeys([*cf, *self.popular]))

            # Customer taste = combined text of their latest products
            bought = text_matrix[row_of[self.history[customer]].values]
            profile = normalize(np.asarray(bought.sum(axis=0))).ravel()

            content = text_matrix[row_of[candidates].values] @ profile
            collab = np.array([cf.get(c, item_scores.min()) for c in candidates])
            out[customer] = (candidates, scale(collab), scale(content))
        return out

    def rank(self, signal, alpha, k=10):
        candidates, collab, content = signal
        final = alpha * collab + (1 - alpha) * content
        return [(candidates[i], final[i], collab[i], content[i])
                for i in np.argsort(-final)[:k]]

    def recommend(self, customer_id, k=10):
        signal = self.signals([customer_id]).get(customer_id)

        if signal is None:   # cold start: new customer
            ranked = [(a, 0.0, 0.0, 0.0) for a in self.popular[:k]]
        else:
            ranked = self.rank(signal, self.alpha, k)

        results = []
        for article_id, score, collab, content in ranked:
            if signal is None:
                reason = "Trending this week"
            elif self.alpha * collab >= (1 - self.alpha) * content:
                reason = "Customers with similar purchases also bought this"
            else:
                reason = "Matches the style of your recent purchases"
            item = info.loc[article_id]
            results.append({
                "article_id": article_id,
                "name": item["prod_name"],
                "type": item["product_type_name"],
                "colour": item["colour_group_name"],
                "score": round(float(score), 3),
                "reason": reason,
            })
        return results


if __name__ == "__main__":
    train = load_purchases("data/train.csv")
    valid = load_purchases("data/valid.csv")
    hybrid = HybridRecommender(train)

    # Try several weights on 10,000 customers
    everyone = valid["customer_id"].drop_duplicates()
    sample = everyone.sample(10000, random_state=42)
    truth = valid[valid["customer_id"].isin(sample)]
    signals = hybrid.signals(sample)
    popular = hybrid.popular[:10]

    for alpha in [0.0, 0.2, 0.4, 0.6, 0.8, 0.9, 1.0]:
        def recommend(c):
            if c not in signals:
                return popular
            return [r[0] for r in hybrid.rank(signals[c], alpha)]

        s = evaluate(recommend, truth)
        print(f"alpha={alpha}: " + "  ".join(f"{n} {v:.4f}" for n, v in s.items()))