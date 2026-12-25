from project.backend.src.hybrid import HybridRecommender   # keep this import first

import pandas as pd
from project.backend.src.popularity import load_purchases
from project.backend.src.collaborative import recommend_many
from project.backend.src.evaluate import evaluate

# Train on everything before the test week
train = pd.concat([load_purchases("data/train.csv"),
                   load_purchases("data/valid.csv")], ignore_index=True)
test = load_purchases("data/test.csv")

h = HybridRecommender(train, alpha=0.4)
customers = test["customer_id"].unique()
popular = h.popular[:10]
cf = recommend_many(h.model, h.matrix, h.customers, h.items, customers)
signals = h.signals(customers)


def hybrid_recs(c):
    if c not in signals:
        return popular
    return [r[0] for r in h.rank(signals[c], h.alpha)]


models = {
    "Popularity": lambda c: popular,
    "Collaborative": lambda c: cf.get(c, popular),
    "Hybrid": hybrid_recs,
}
table = pd.DataFrame({name: evaluate(rec, test) for name, rec in models.items()}).T
print(table.round(4))
table.to_csv("data/results.csv")