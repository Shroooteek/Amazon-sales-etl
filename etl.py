import sys
import pandas as pd
import sqlite3

# ---------- EXTRACT ----------
file_path = sys.argv[1]
df = pd.read_csv(file_path, dtype=str)

rows_read = len(df)
print("Rows read:", rows_read)

# ---------- TRANSFORM ----------

# Step 1: Remove extra spaces from column names
df.columns = df.columns.str.strip()

# Step 2: Remove the column we do not need
df = df.drop(columns=["Unnamed: 22"])

# Step 3: Remove repeated rows
# Compare all columns except "index"
columns_to_compare = list(df.columns)
columns_to_compare.remove("index")

rows_before = len(df)
df = df.drop_duplicates(subset=columns_to_compare)
rows_after = len(df)

repeats_removed = rows_before - rows_after
print("Repeats removed:", repeats_removed)

# Step 4: Convert text into dates and numbers
df["Date"] = pd.to_datetime(df["Date"], format="%m-%d-%y")
df["index"] = pd.to_numeric(df["index"])
df["Qty"] = pd.to_numeric(df["Qty"])
df["Amount"] = pd.to_numeric(df["Amount"])

# Step 5: Clean the state names
df["ship-state"] = df["ship-state"].fillna("UNKNOWN")
df["ship-state"] = df["ship-state"].str.strip()
df["ship-state"] = df["ship-state"].str.upper()

state_corrections = {
    "NEW DELHI": "DELHI",
    "RAJSHTHAN": "RAJASTHAN",
    "RAJSTHAN": "RAJASTHAN",
    "RJ": "RAJASTHAN",
    "PB": "PUNJAB",
    "PUNJAB/MOHALI/ZIRAKPUR": "PUNJAB",
    "ORISSA": "ODISHA",
    "PONDICHERRY": "PUDUCHERRY",
    "AR": "ARUNACHAL PRADESH",
    "NL": "NAGALAND",
    "APO": "UNKNOWN"
}
df["ship-state"] = df["ship-state"].replace(state_corrections)

# Step 6: Mark the valid sales
cancelled = df["Status"].str.contains("Cancelled")
returned = df["Status"].str.contains("Return")
rejected = df["Status"].str.contains("Rejected")
lost = df["Status"].str.contains("Lost")

good_status = ~(cancelled | returned | rejected | lost)
has_amount = df["Amount"].notna()
has_quantity = df["Qty"] > 0

df["is_valid_sale"] = good_status & has_amount & has_quantity

# ---------- CHECK ----------
valid_sales = df[df["is_valid_sale"] == True]
total_sales = valid_sales["Amount"].sum()

print("Clean rows:", len(df))
print("Valid sales rows:", len(valid_sales))
print("Sales:", round(total_sales, 2))
print("Different states:", df["ship-state"].nunique())


# ---------- LOAD ----------

# Step 1: Save dates as year-month-day
df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")

# Step 2: Connect to the database
connection = sqlite3.connect("retail.db")

# Step 3: Check if the sales table already exists
table_query = """
SELECT name
FROM sqlite_master
WHERE type = 'table'
  AND name = 'sales'
"""
table_check = pd.read_sql(table_query, connection)

# Step 4: Keep only the rows not already in the database
if len(table_check) == 0:
    new_rows = df
else:
    index_query = """
    SELECT "index"
    FROM sales
    """
    old_rows = pd.read_sql(index_query, connection)

    old_index_numbers = old_rows["index"]
    already_loaded = df["index"].isin(old_index_numbers)
    new_rows = df[~already_loaded]

# Step 5: Add the new rows to the sales table
new_rows.to_sql(
    "sales",
    connection,
    if_exists="append",
    index=False
)
print("New rows added:", len(new_rows))

# ---------- CHECK USING SQL ----------

# Count all rows
total_query = """
SELECT COUNT(*) AS total_rows
FROM sales
"""
total_result = pd.read_sql(total_query, connection)
total_rows = total_result["total_rows"][0]
print("Total rows in database:", total_rows)

# Count valid sales and add their amounts
valid_query = """
SELECT
    COUNT(*) AS valid_rows,
    ROUND(SUM(Amount), 2) AS total_sales
FROM sales
WHERE is_valid_sale = 1
"""
valid_result = pd.read_sql(valid_query, connection)
valid_rows = valid_result["valid_rows"][0]
total_sales = valid_result["total_sales"][0]
print("Total valid sales rows:", valid_rows)
print("Total sales in database:", total_sales)

# ---------- EXPORT FOR POWER BI ----------

export_query = """
SELECT *
FROM sales
"""
all_sales = pd.read_sql(export_query, connection)

all_sales.to_csv(
    "output/sales_clean.csv",
    index=False
)
print("Saved file: output/sales_clean.csv")

connection.close()
