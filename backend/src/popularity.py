import pandas as pd

articles = pd.read_csv("data/articles_clean.csv", dtype={"article_id": str})
info = articles.set_index("article_id")


def load_purchases(path="data/train.csv"):
    return pd.read_csv(path, dtype={"article_id": str}, parse_dates=["t_dat"])


def top_ids(purchases, k=10, days=7):
    """Products bought by the most customers in the latest days."""
    start = purchases["t_dat"].max() - pd.Timedelta(days=days - 1)
    recent = purchases[purchases["t_dat"] >= start]
    counts = recent.groupby("article_id")["customer_id"].nunique()
    return counts.sort_values(ascending=False).head(k)


def popular_items(purchases, k=10):
    results = []
    for article_id, buyers in top_ids(purchases, k).items():
        item = info.loc[article_id]
        results.append({
            "article_id": article_id,
            "name": item["prod_name"],
            "type": item["product_type_name"],
            "colour": item["colour_group_name"],
            "buyers": int(buyers),
            "reason": "Trending this week",
        })
    return results


if __name__ == "__main__":
    train = load_purchases()
    print(pd.DataFrame(popular_items(train)))