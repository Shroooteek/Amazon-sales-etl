import pandas as pd

df = pd.read_csv("data/raw/Amazon Sale Report.csv", dtype=str)
date = pd.to_datetime(df["Date"], format="%m-%d-%y")

batch1 = df[date < "2022-06-01"]
batch2 = df[date >= "2022-06-01"]

batch1.to_csv("data/batches/batch1.csv", index=False)
batch2.to_csv("data/batches/batch2.csv", index=False)

print("Batch 1:", len(batch1))
print("Batch 2:", len(batch2))