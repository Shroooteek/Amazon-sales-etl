import pandas as pd

df = pd.read_csv("data/batches/batch1.csv", low_memory=False)

print("Rows and columns:", df.shape)
print("\nColumn names:", df.columns.tolist())
print("\nMissing values:\n", df.isna().sum())
print("\nRepeated rows:", df.drop(columns="index").duplicated().sum())
print("\nStatus values:\n", df["Status"].value_counts())
print("\nState spellings:\n", df["ship-state"].value_counts().to_string())