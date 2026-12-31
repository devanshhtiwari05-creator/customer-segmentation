import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

with sqlite3.connect("data/processed/retail.db") as con:
    con.executescript(Path("sql/views.sql").read_text())
    rfm = pd.read_sql("SELECT * FROM rfm", con)
    retention = pd.read_sql("SELECT * FROM retention", con)

def segment(row):
    r, f = row["r_score"], row["f_score"]
    if r >= 4 and f >= 4: return "Champions"
    if r >= 3 and f >= 3: return "Loyal"
    if r >= 4: return "New or Promising"
    if r == 3: return "Needs Attention"
    if f >= 3: return "At Risk"
    return "Hibernating"

rfm["segment"] = rfm.apply(segment, axis=1)
print(rfm["segment"].value_counts())

X = StandardScaler().fit_transform(np.log1p(rfm[["recency", "frequency", "monetary"]]))
for k in range(2, 9):
    labels = KMeans(n_clusters=k, n_init=10, random_state=42).fit_predict(X)
    print("k =", k, "silhouette =", round(silhouette_score(X, labels), 3))

BEST_K = 4
rfm["cluster"] = KMeans(n_clusters=BEST_K, n_init=10, random_state=42).fit_predict(X)
print(rfm.groupby("cluster")[["recency", "frequency", "monetary"]].median())

rfm.to_csv("data/processed/customers.csv", index=False)
retention.to_csv("data/processed/retention.csv", index=False)
print("Done")