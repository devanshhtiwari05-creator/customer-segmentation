import sqlite3
import pandas as pd

print("Reading Excel, please wait...")
sheets = pd.read_excel("data/raw/online_retail_II.xlsx", sheet_name=None,
                       dtype={"Invoice": str, "StockCode": str})
df = pd.concat(sheets.values(), ignore_index=True)
df.columns = ["invoice", "stock_code", "description", "quantity",
              "invoice_date", "price", "customer_id", "country"]
print("Raw rows:", len(df))

df = df.drop_duplicates()
df = df.dropna(subset=["customer_id"])
df = df[~df["invoice"].str.startswith("C", na=False)]      # cancellations
df = df[(df["quantity"] > 0) & (df["price"] > 0)]
df = df[df["stock_code"].str.match(r"^\d{5}", na=False)]   # real products only

df["customer_id"] = df["customer_id"].astype(int)
df["revenue"] = df["quantity"] * df["price"]
print("Clean rows:", len(df), "Customers:", df["customer_id"].nunique())

df.to_csv("data/processed/sales.csv", index=False)
with sqlite3.connect("data/processed/retail.db") as con:
    df.to_sql("sales", con, if_exists="replace", index=False)
print("Done")