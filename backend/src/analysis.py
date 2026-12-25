from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from project.backend.src.popularity import load_purchases, info

df = pd.concat([load_purchases(f"data/{n}.csv")
                for n in ("train", "valid", "test")], ignore_index=True)
out = Path("reports")
out.mkdir(exist_ok=True)

per_customer = df.groupby("customer_id").size()
per_item = df.groupby("article_id").size().sort_values(ascending=False)
sparsity = 1 - len(df[["customer_id", "article_id"]].drop_duplicates()) / (
    len(per_customer) * len(per_item))

print("Purchases:", len(df))
print("Customers:", len(per_customer), " Products sold:", len(per_item))
print("Median purchases per customer:", per_customer.median())
print(f"Customers who bought only once: {(per_customer == 1).mean():.1%}")
print(f"Share of sales from top 10% of products: "
      f"{per_item.head(len(per_item) // 10).sum() / len(df):.1%}")
print(f"Matrix sparsity: {sparsity:.4%}")


def save(name, title):
    plt.title(title)
    plt.tight_layout()
    plt.savefig(out / f"{name}.png", dpi=150)
    plt.close()


per_customer.clip(upper=30).plot.hist(bins=30)
plt.xlabel("Purchases (30 means 30 or more)")
save("purchases_per_customer", "Interaction frequency")

top = per_item.head(10)
plt.barh([f"{info.loc[i, 'prod_name']} ({i[-4:]})" for i in top.index], top.values)
plt.gca().invert_yaxis()
save("top_products", "Most purchased products")

groups = df["article_id"].map(info["product_group_name"]).value_counts().head(8)
groups.plot.barh()
plt.gca().invert_yaxis()
save("product_groups", "Purchases by product group")

df.groupby("t_dat").size().plot(figsize=(9, 4))
save("daily_purchases", "Purchases per day")

print("Charts saved in the reports folder")