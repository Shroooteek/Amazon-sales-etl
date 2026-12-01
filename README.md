# Amazon India Sales ETL Pipeline and Dashboard

This project cleans Amazon India sales data with Python, stores it in SQLite and shows the results in Power BI.

`CSV → Python (pandas) → SQLite → CSV → Power BI`

![Dashboard](images/dashboard.png)

## Dataset
- [Amazon Sale Report](https://github.com/pankaj2002pk/Amazon-Sales-Analytics-Dashboard) (public practice data)
- 128,975 raw rows, 31 March to 29 June 2022
- The data is not included in this repository

## Procedure
1. **Split:** `split.py` creates batch 1 (31 March to 31 May) and batch 2 (June).
2. **Explore:** `explore.py` checks batch 1 for missing values, repeats, statuses and state spellings.
3. **Extract:** `etl.py` reads one batch.
4. **Transform:**
   - Tidies column names and drops `Unnamed: 22`
   - Removes repeated rows (ignoring `index`)
   - Converts dates and numbers
   - Standardises state names (some short forms are judgement calls)
   - Marks valid sales
5. **Load:** adds only new rows to SQLite, using `index` to identify them.
6. **Export:** saves the full table as a CSV.
7. **Visualise:** Power BI reads the CSV.
8. **Test:** June is loaded as a second batch. Loading a batch again adds no rows.

## What is a valid sale?
A row with an amount, quantity above zero, and a status that is not cancelled, returned, returning, rejected or lost. Invalid rows stay in the database.

## Pipeline results
| Measure | Batch 1 | After batch 2 |
|---|---|---|
| Rows in database | 91,273 | 128,969 |
| Valid sales rows | 76,458 | 108,300 |
| Sales (INR) | 49,233,142 | 70,284,203 |

## Dashboard
- Total sales, orders, units sold and average order value
- Daily sales trend
- Sales by category and top 10 states
- Order status, overall and by fulfilment type
- Filters for date, category and state

## Key insights (full period)
- **Overall:** INR 7.03 crore sales, 101,074 orders, 108,687 units, about INR 695 per order.
- **Trend:** average daily sales fell from about INR 8.6 lakh in April to 7.6 lakh in May and 7.3 lakh in June (up to 29 June).
- **Products:** Sets (about 50%) and kurtas (27%) make up about 77% of sales.
- **Location:** Maharashtra (17%) and Karnataka (14%) lead.
- **Cancellations:** 14.2% of rows overall; 17.5% for merchant-fulfilled and 12.8% for Amazon-fulfilled.

## Suggested actions
- Investigate which categories and states drove the sales decline.
- Monitor stock for sets and kurtas.
- Check why merchant-fulfilled rows are cancelled more often.

## How to run (Windows Command Prompt)
```
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
mkdir data\raw data\batches output
```
Put `Amazon Sale Report.csv` in `data\raw`, then run:
```
python split.py
python etl.py data/batches/batch1.csv
python etl.py data/batches/batch2.csv
```
In Power BI, load `output/sales_clean.csv`. Click **Refresh** after later runs.

## Tools
Python, pandas, SQL, SQLite, Power BI

## Limitations
- Only about three months of data
- Rows already in the database are not updated
- No cost data, so profit is not analysed
- The data shows differences, not their causes