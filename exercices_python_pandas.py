# Dataset revision Python / pandas - BNP ODIN / Post-trade
import pandas as pd

transactions = pd.read_csv("transactions_post_trade.csv")
clients = pd.read_csv("clients.csv")
products = pd.read_csv("products.csv")

# 1. Comprendre la structure
print(transactions.head())
print(transactions.info())
print(transactions.describe())

# 2. Valeurs manquantes
print(transactions.isnull().sum())

# 3. Doublons
print(transactions.duplicated().sum())
print(transactions[transactions.duplicated(subset=["transaction_id"], keep=False)])

# 4. Montants anormaux
anomalies_amount = transactions[
    (transactions["amount"].isnull()) |
    (transactions["amount"] <= 0) |
    (transactions["amount"] > 1_000_000)
]
print(anomalies_amount)

# 5. Dates incohérentes
transactions["trade_date"] = pd.to_datetime(transactions["trade_date"], errors="coerce")
transactions["settlement_date"] = pd.to_datetime(transactions["settlement_date"], errors="coerce")
bad_dates = transactions[transactions["settlement_date"] < transactions["trade_date"]]
print(bad_dates)

# 6. Reporting par statut
report_status = transactions.groupby("status").agg(
    nb_transactions=("transaction_id", "count"),
    total_amount=("amount", "sum"),
    avg_amount=("amount", "mean")
).reset_index()
print(report_status)

# 7. Jointure avec clients et produits
df = transactions.merge(clients, on="client_id", how="left").merge(products, on="product_id", how="left")
print(df.head())

# 8. KPI par classe d'actif
report_asset = df.groupby("asset_class").agg(
    nb_transactions=("transaction_id", "count"),
    total_amount=("amount", "sum"),
    avg_amount=("amount", "mean")
).reset_index().sort_values("total_amount", ascending=False)
print(report_asset)

# 9. Catégorie de risque opérationnel
def risk_category(row):
    if row["regulatory_flag"] == "BLOCKED" or row["status"] == "FAILED":
        return "High Risk"
    elif row["regulatory_flag"] == "REVIEW" or row["status"] == "PENDING":
        return "Medium Risk"
    return "Low Risk"

df["operational_risk"] = df.apply(risk_category, axis=1)
print(df["operational_risk"].value_counts())

# 10. Export reporting
df.to_csv("transactions_analysees.csv", index=False)
