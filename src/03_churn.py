import sqlite3
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

with sqlite3.connect("data/processed/retail.db") as con:
    df = pd.read_sql("SELECT * FROM sales", con, parse_dates=["invoice_date"])

def features(data, cutoff):
    past = data[data["invoice_date"] < cutoff]
    f = past.groupby("customer_id").agg(
        first=("invoice_date", "min"), last=("invoice_date", "max"),
        frequency=("invoice", "nunique"), monetary=("revenue", "sum"),
        products=("stock_code", "nunique"))
    f["recency"] = (cutoff - f["last"]).dt.days
    f["tenure"] = (cutoff - f["first"]).dt.days
    f["avg_order"] = f["monetary"] / f["frequency"]
    return f.drop(columns=["first", "last"])

# Churned = no purchase in the 90 days after the cutoff
end = df["invoice_date"].max()
cutoff = end - pd.Timedelta(days=90)
X = features(df, cutoff)
active_later = set(df.loc[df["invoice_date"] >= cutoff, "customer_id"])
y = (~X.index.isin(active_later)).astype(int)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42)

models = {
    "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    "forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=20, random_state=42),
}
scores = {}
for name, model in models.items():
    model.fit(X_train, y_train)
    scores[name] = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
    print(name, "AUC:", round(scores[name], 3))
    print(classification_report(y_test, model.predict(X_test)))

best = models[max(scores, key=scores.get)]
now = features(df, end + pd.Timedelta(days=1))
customers = pd.read_csv("data/processed/customers.csv")
risk = pd.Series(best.predict_proba(now[X.columns])[:, 1], index=now.index)
customers["churn_probability"] = customers["customer_id"].map(risk).round(3)
customers.to_csv("data/processed/customers.csv", index=False)
print("Done")