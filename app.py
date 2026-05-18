import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="ODIN - Data Quality & Reporting",
    page_icon="",
    layout="wide"
)

st.title(" ODIN – Analyse Data Quality & Reporting Post-Trade")

st.markdown("""
Cette application présente le travail réalisé sur des données post-trade :
analyse des données brutes, détection des incohérences, nettoyage, jointures
et préparation d’un dataset final exploitable dans Power BI.
""")

@st.cache_data
def load_data():
    clients = pd.read_csv("clients.csv")
    products = pd.read_csv("products.csv")
    transactions = pd.read_csv("transactions_post_trade.csv")
    return clients, products, transactions

try:
    clients, products, transactions = load_data()
except FileNotFoundError as e:
    st.error("Un fichier est introuvable. Vérifie les noms : clients.csv, products.csv, transactions_post_trade.csv")
    st.code(str(e))
    st.stop()

clients_raw = clients.copy()
products_raw = products.copy()
transactions_raw = transactions.copy()

transactions["trade_date"] = pd.to_datetime(transactions["trade_date"], errors="coerce")
transactions["settlement_date"] = pd.to_datetime(transactions["settlement_date"], errors="coerce")

page = st.sidebar.radio(
    "Navigation",
    [
        "1. Vue d’ensemble",
        "2. Données brutes",
        "3. Qualité des données",
        "4. Nettoyage",
        "5. Jointures",
        "6. KPI & Visualisations",
        "7. Export Power BI"
    ]
)

def missing_table(df):
    missing = df.isnull().sum().reset_index()
    missing.columns = ["Colonne", "Valeurs manquantes"]
    return missing

# ===============================
# NETTOYAGE
# ===============================

doublons_transactions = transactions.duplicated().sum()
doublons_clients = clients.duplicated().sum()
doublons_products = products.duplicated().sum()

anomalies_dates = transactions[
    transactions["settlement_date"] < transactions["trade_date"]
]

transactions_clean = transactions.copy()
transactions_clean = transactions_clean.drop_duplicates()
transactions_clean = transactions_clean.dropna(subset=["trade_date", "settlement_date"])
transactions_clean = transactions_clean[
    transactions_clean["settlement_date"] >= transactions_clean["trade_date"]
]
transactions_clean = transactions_clean.dropna(subset=["amount"])
transactions_clean = transactions_clean.dropna(subset=["client_id"])
transactions_clean = transactions_clean.reset_index(drop=True)

clients_clean = clients.copy()

if "country" in clients_clean.columns:
    clients_clean["country"] = clients_clean["country"].fillna("unknown")

if "risk_level" in clients_clean.columns:
    clients_clean["risk_level"] = clients_clean["risk_level"].fillna(
        clients_clean["risk_level"].mode()[0]
    )

clients_clean = clients_clean.drop_duplicates().reset_index(drop=True)

products_clean = products.copy()
products_clean = products_clean.drop_duplicates().reset_index(drop=True)

# ===============================
# JOINTURES CORRIGÉES
# ===============================

df_final = transactions_clean.merge(
    clients_clean,
    on="client_id",
    how="left"
)

df_final = df_final.merge(
    products_clean,
    on="product_id",
    how="left"
)

df_final["settlement_delay"] = (
    df_final["settlement_date"] - df_final["trade_date"]
).dt.days

# ===============================
# PAGE 1
# ===============================

if page == "1. Vue d’ensemble":
    st.header("1. Vue d’ensemble du projet")

    col1, col2, col3 = st.columns(3)
    col1.metric("Transactions brutes", transactions_raw.shape[0])
    col2.metric("Clients", clients_raw.shape[0])
    col3.metric("Produits", products_raw.shape[0])

    col4, col5, col6 = st.columns(3)
    col4.metric("Transactions nettoyées", transactions_clean.shape[0])
    col5.metric("Clients nettoyés", clients_clean.shape[0])
    col6.metric("Produits nettoyés", products_clean.shape[0])

    st.metric("Dataset final après jointures", df_final.shape[0])

# ===============================
# PAGE 2
# ===============================

elif page == "2. Données brutes":
    st.header("2. Données brutes")

    st.subheader("Transactions")
    st.dataframe(transactions_raw.head(20), use_container_width=True)

    st.subheader("Clients")
    st.dataframe(clients_raw.head(20), use_container_width=True)

    st.subheader("Produits")
    st.dataframe(products_raw.head(20), use_container_width=True)

# ===============================
# PAGE 3
# ===============================

elif page == "3. Qualité des données":
    st.header("3. Contrôle qualité des données")

    st.subheader("Valeurs manquantes")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.write("Transactions")
        st.dataframe(missing_table(transactions_raw), use_container_width=True)

    with col2:
        st.write("Clients")
        st.dataframe(missing_table(clients_raw), use_container_width=True)

    with col3:
        st.write("Produits")
        st.dataframe(missing_table(products_raw), use_container_width=True)

    st.subheader("Doublons")

    col1, col2, col3 = st.columns(3)
    col1.metric("Doublons transactions", doublons_transactions)
    col2.metric("Doublons clients", doublons_clients)
    col3.metric("Doublons produits", doublons_products)

    if doublons_transactions > 0:
        st.write("Doublons détectés dans les transactions")
        st.dataframe(transactions[transactions.duplicated(keep=False)], use_container_width=True)

    st.subheader("Anomalies temporelles")

    st.metric("settlement_date < trade_date", anomalies_dates.shape[0])
    st.dataframe(anomalies_dates, use_container_width=True)

# ===============================
# PAGE 4
# ===============================

elif page == "4. Nettoyage":
    st.header("4. Nettoyage des données")

    st.markdown("""
    Traitements appliqués :
    - conversion des dates ;
    - suppression des doublons exacts ;
    - suppression des dates manquantes ;
    - suppression des incohérences temporelles ;
    - suppression des transactions sans montant ;
    - suppression des transactions sans client ;
    - nettoyage des valeurs manquantes dans la table clients.
    """)

    col1, col2 = st.columns(2)
    col1.metric("Avant nettoyage", transactions_raw.shape[0])
    col2.metric("Après nettoyage", transactions_clean.shape[0])

    st.subheader("Transactions nettoyées")
    st.dataframe(transactions_clean.head(30), use_container_width=True)

    check = transactions_clean[
        transactions_clean["settlement_date"] < transactions_clean["trade_date"]
    ]

    if check.empty:
        st.success("Aucune incohérence temporelle restante.")
    else:
        st.warning("Il reste des incohérences temporelles.")
        st.dataframe(check)

# ===============================
# PAGE 5
# ===============================

elif page == "5. Jointures":
    st.header("5. Jointures")

    st.markdown("""
    Jointures réalisées :
    - transactions_clean + clients_clean via client_id ;
    - résultat précédent + products_clean via product_id.
    """)

    st.metric("Lignes dataset final", df_final.shape[0])
    st.metric("Colonnes dataset final", df_final.shape[1])

    st.subheader("Dataset final")
    st.dataframe(df_final.head(30), use_container_width=True)

    st.subheader("Valeurs manquantes après jointure")
    st.dataframe(missing_table(df_final), use_container_width=True)

# ===============================
# PAGE 6
# ===============================

elif page == "6. KPI & Visualisations":
    st.header("6. KPI & Visualisations")

    total_transactions = df_final["transaction_id"].nunique()
    total_amount = df_final["amount"].sum()
    avg_amount = df_final["amount"].mean()
    review_count = df_final[df_final["regulatory_flag"] == "REVIEW"].shape[0]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Transactions", total_transactions)
    col2.metric("Montant total", f"{total_amount:,.2f}")
    col3.metric("Montant moyen", f"{avg_amount:,.2f}")
    col4.metric("Transactions REVIEW", review_count)

    st.subheader("Transactions par statut")
    status_df = df_final["status"].value_counts().reset_index()
    status_df.columns = ["status", "count"]

    fig_status = px.bar(
        status_df,
        x="status",
        y="count",
        title="Nombre de transactions par statut"
    )
    st.plotly_chart(fig_status, use_container_width=True)

    st.subheader("Montant total par devise")
    currency_df = df_final.groupby("currency", as_index=False)["amount"].sum()

    fig_currency = px.bar(
        currency_df,
        x="currency",
        y="amount",
        title="Montant total par devise"
    )
    st.plotly_chart(fig_currency, use_container_width=True)

    st.subheader("Montant total par desk")
    desk_df = df_final.groupby("desk", as_index=False)["amount"].sum()

    fig_desk = px.bar(
        desk_df,
        x="desk",
        y="amount",
        title="Montant total par desk"
    )
    st.plotly_chart(fig_desk, use_container_width=True)

    st.subheader("Délai moyen de règlement")
    st.metric("Délai moyen", f"{df_final['settlement_delay'].mean():.2f} jours")

# ===============================
# PAGE 7
# ===============================

elif page == "7. Export Power BI":
    st.header("7. Export Power BI")

    st.markdown("""
    Le dataset final est prêt à être téléchargé puis importé dans Power BI.
    """)

    st.dataframe(df_final.head(30), use_container_width=True)

    csv = df_final.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Télécharger odin_final.csv",
        data=csv,
        file_name="odin_final.csv",
        mime="text/csv"
    )

    st.success("Dataset final prêt pour Power BI.")