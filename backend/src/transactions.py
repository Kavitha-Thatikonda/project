import pandas as pd

# Read the big file in pieces and keep only recent purchases
parts = []
for chunk in pd.read_csv("data/transactions_train.csv",
                         usecols=["t_dat", "customer_id", "article_id"],
                         dtype={"article_id": str},
                         parse_dates=["t_dat"],
                         chunksize=1_000_000):
    parts.append(chunk[chunk["t_dat"] >= "2020-07-01"])
    print(".", end="", flush=True)   # shows progress

df = pd.concat(parts, ignore_index=True)

# Split by time: last week = test, the week before = validation
last_day = df["t_dat"].max()
test_start = last_day - pd.Timedelta(days=6)
valid_start = test_start - pd.Timedelta(days=7)

train = df[df["t_dat"] < valid_start]
valid = df[(df["t_dat"] >= valid_start) & (df["t_dat"] < test_start)]
test = df[df["t_dat"] >= test_start]

train.to_csv("data/train.csv", index=False)
valid.to_csv("data/valid.csv", index=False)
test.to_csv("data/test.csv", index=False)

print()
for name, part in [("train", train), ("valid", valid), ("test", test)]:
    print(name, "rows:", len(part), "customers:", part["customer_id"].nunique(),
          "from", part["t_dat"].min().date(), "to", part["t_dat"].max().date())