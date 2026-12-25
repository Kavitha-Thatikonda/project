import pandas as pd

# Read IDs as text so leading zeros stay
df = pd.read_csv("data/articles.csv", dtype={"article_id": str})

columns = ["article_id", "prod_name", "product_type_name",
           "product_group_name", "colour_group_name",
           "index_group_name", "detail_desc"]
df = df[columns]

# Fill missing descriptions
df["detail_desc"] = df["detail_desc"].fillna("")

# Join the useful words into one text per product
text_columns = columns[1:]
df["content"] = df[text_columns].agg(" ".join, axis=1).str.lower()

df.to_csv("data/articles_clean.csv", index=False)
print("Products:", len(df))
print(df[["article_id", "content"]].head())