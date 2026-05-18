import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =====================================================
# CONFIGURATION PAGE
# =====================================================

st.set_page_config(
    page_title="ODIN - Data Quality & Reporting",
    layout="wide"
)

# =====================================================
# STYLE CSS PERSONNALISÉ
# =====================================================

st.markdown("""
<style>
    .stApp {
        background-color: #F6F8FB;
        color: #1F2937;
    }

    .main-title {
        font-size: 42px;
        font-weight: 800;
        color: #0F172A;
        margin-bottom: 8px;
    }

    .subtitle {
        font-size: 17px;
        color: #475569;
        margin-bottom: 25px;
        line-height: 1.6;
    }

    .hero-box {
        background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 100%);
        padding: 32px;
        border-radius: 20px;
        color: white;
        margin-bottom: 25px;
        box-shadow: 0 10px 25px rgba(15, 23, 42, 0.18);
    }

    .hero-box h1 {
        color: white;
        font-size: 36px;
        margin-bottom: 10px;
    }

    .hero-box p {
        color: #DDEAFE;
        font-size: 16px;
        line-height: 1.6;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 20px;
        border-radius: 16px;
        border: 1px solid #E5E7EB;
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.06);
    }

    .section-card {
        background-color: white;
        padding: 24px;
        border-radius: 18px;
        border: 1px solid #E5E7EB;
        margin-bottom: 22px;
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.05);
    }

    .section-title {
        font-size: 26px;
        font-weight: 750;
        color: #0F172A;
        margin-bottom: 8px;
    }

    .section-text {
        font-size: 15.5px;
        color: #475569;
        line-height: 1.6;
        margin-bottom: 15px;
    }

    .info-box {
        background-color: #EFF6FF;
        color: #1E3A8A;
        padding: 18px;
        border-radius: 14px;
        border-left: 5px solid #3B82F6;
        margin-bottom: 18px;
    }

    .success-box {
        background-color: #ECFDF5;
        color: #065F46;
        padding: 18px;
        border-radius: 14px;
        border-left: 5px solid #10B981;
        margin-bottom: 18px;
    }

    .warning-box {
        background-color: #FFF7ED;
        color: #9A3412;
        padding: 18px;
        border-radius: 14px;
        border-left: 5px solid #F97316;
        margin-bottom: 18px;
    }

    div.stButton > button {
        width: 100%;
        height: 52px;
        border-radius: 12px;
        background-color: white;
        color: #0F172A;
        border: 1px solid #CBD5E1;
        font-weight: 650;
        transition: 0.2s;
    }

    div.stButton > button:hover {
        background-color: #1E3A8A;
        color: white;
        border: 1px solid #1E3A8A;
    }

    .small-label {
        font-size: 13px;
        color: #64748B;
        margin-top: -5px;
    }

    footer {
        visibility: hidden;
    }

    header {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)

# =====================================================
# CHARGEMENT DONNÉES
# =====================================================

BASE_DIR = Path(__file__).parent

@st.cache_data
def load_data():
    clients = pd.read_csv(BASE_DIR / "clients.csv")
    products = pd.read_csv(BASE_DIR / "products.csv")
    transactions = pd.read_csv(BASE_DIR / "transactions_post_trade.csv")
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

# =====================================================
# NETTOYAGE
# =====================================================

def missing_table(df):
    missing = df.isnull().sum().reset_index()
    missing.columns = ["Colonne", "Valeurs manquantes"]
    return missing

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

df_final = (
    transactions_clean
    .merge(clients_clean, on="client_id", how="left")
    .merge(products_clean, on="product_id", how="left")
)

df_final["settlement_delay"] = (
    df_final["settlement_date"] - df_final["trade_date"]
).dt.days

# =====================================================
# HEADER
# =====================================================

st.markdown("""
<div class="hero-box">
    <h1>ODIN — Data Quality & Reporting Post-Trade</h1>
    <p>
    Une application pensée pour présenter une démarche complète de Data Analyst :
    comprendre les données, détecter les incohérences, nettoyer les datasets,
    réaliser les jointures et produire une base finale exploitable dans Power BI.
    </p>
</div>
""", unsafe_allow_html=True)

# =====================================================
# NAVBAR HORIZONTALE
# =====================================================

pages = [
    "Vue d’ensemble",
    "Données brutes",
    "Qualité des données",
    "Nettoyage",
    "Jointures",
    "KPI & Visualisations",
    "Export Power BI"
]

if "page" not in st.session_state:
    st.session_state.page = "Vue d’ensemble"

cols = st.columns(len(pages))

for i, p in enumerate(pages):
    with cols[i]:
        if st.button(p):
            st.session_state.page = p

page = st.session_state.page

st.markdown("<br>", unsafe_allow_html=True)

# =====================================================
# PAGE 1 — VUE D’ENSEMBLE
# =====================================================

if page == "Vue d’ensemble":

    st.markdown("""
    <div class="section-card">
        <div class="section-title">Vue d’ensemble du projet</div>
        <div class="section-text">
        Cette page résume le parcours complet du projet. L’objectif n’est pas seulement
        d’afficher des chiffres, mais de montrer une démarche de travail claire :
        partir de données brutes, comprendre leurs limites, les fiabiliser, puis produire
        une base propre et exploitable.
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    col1.metric("Transactions brutes", transactions_raw.shape[0])
    col2.metric("Clients", clients_raw.shape[0])
    col3.metric("Produits", products_raw.shape[0])

    col4, col5, col6 = st.columns(3)
    col4.metric("Transactions nettoyées", transactions_clean.shape[0])
    col5.metric("Clients nettoyés", clients_clean.shape[0])
    col6.metric("Produits nettoyés", products_clean.shape[0])

    st.metric("Dataset final après jointures", df_final.shape[0])

    st.markdown("""
    <div class="info-box">
    Le projet suit une logique professionnelle : analyse initiale, contrôle qualité,
    nettoyage, jointures, KPI et export final pour un usage BI.
    </div>
    """, unsafe_allow_html=True)

# =====================================================
# PAGE 2 — DONNÉES BRUTES
# =====================================================

elif page == "Données brutes":

    st.markdown("""
    <div class="section-card">
        <div class="section-title">Données brutes</div>
        <div class="section-text">
        Cette section montre les fichiers tels qu’ils étaient au départ. Elle permet
        de comprendre la structure initiale avant toute transformation.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Transactions brutes")
    st.dataframe(transactions_raw.head(20), use_container_width=True)

    st.subheader("Clients bruts")
    st.dataframe(clients_raw.head(20), use_container_width=True)

    st.subheader("Produits bruts")
    st.dataframe(products_raw.head(20), use_container_width=True)

# =====================================================
# PAGE 3 — QUALITÉ DES DONNÉES
# =====================================================

elif page == "Qualité des données":

    st.markdown("""
    <div class="section-card">
        <div class="section-title">Contrôle qualité des données</div>
        <div class="section-text">
        Avant de construire des KPI ou des dashboards, il faut s’assurer que les données
        sont fiables. Ici, nous contrôlons les valeurs manquantes, les doublons et les
        incohérences temporelles.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Valeurs manquantes")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("**Transactions**")
        st.dataframe(missing_table(transactions_raw), use_container_width=True)

    with c2:
        st.markdown("**Clients**")
        st.dataframe(missing_table(clients_raw), use_container_width=True)

    with c3:
        st.markdown("**Produits**")
        st.dataframe(missing_table(products_raw), use_container_width=True)

    st.subheader("Doublons exacts")

    d1, d2, d3 = st.columns(3)
    d1.metric("Doublons transactions", doublons_transactions)
    d2.metric("Doublons clients", doublons_clients)
    d3.metric("Doublons produits", doublons_products)

    if doublons_transactions > 0:
        st.markdown("""
        <div class="warning-box">
        Des doublons ont été détectés dans les transactions. Avant suppression,
        ils sont affichés afin de vérifier qu’il s’agit bien de répétitions exactes.
        </div>
        """, unsafe_allow_html=True)

        st.dataframe(transactions[transactions.duplicated(keep=False)], use_container_width=True)

    st.subheader("Incohérences temporelles")

    st.metric("settlement_date < trade_date", anomalies_dates.shape[0])

    st.markdown("""
    <div class="warning-box">
    Une date de règlement antérieure à la date de transaction représente une anomalie métier.
    Dans un contexte post-trade, cette règle de cohérence est essentielle pour fiabiliser l’analyse.
    </div>
    """, unsafe_allow_html=True)

    st.dataframe(anomalies_dates, use_container_width=True)

# =====================================================
# PAGE 4 — NETTOYAGE
# =====================================================

elif page == "Nettoyage":

    st.markdown("""
    <div class="section-card">
        <div class="section-title">Nettoyage des données</div>
        <div class="section-text">
        Cette étape transforme les données brutes en données exploitables. Chaque action
        est guidée par une logique métier : conserver la qualité, éviter les KPI biaisés
        et sécuriser la traçabilité.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="info-box">
    Traitements appliqués : conversion des dates, suppression des doublons exacts,
    exclusion des incohérences temporelles, suppression des montants manquants et
    des transactions sans client.
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    col1.metric("Avant nettoyage", transactions_raw.shape[0])
    col2.metric("Après nettoyage", transactions_clean.shape[0])

    st.subheader("Transactions nettoyées")
    st.dataframe(transactions_clean.head(30), use_container_width=True)

    check = transactions_clean[
        transactions_clean["settlement_date"] < transactions_clean["trade_date"]
    ]

    if check.empty:
        st.markdown("""
        <div class="success-box">
        Aucune incohérence temporelle restante. Le dataset transactions est prêt pour les jointures.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.warning("Il reste des incohérences temporelles.")
        st.dataframe(check)

# =====================================================
# PAGE 5 — JOINTURES
# =====================================================

elif page == "Jointures":

    st.markdown("""
    <div class="section-card">
        <div class="section-title">Jointures entre les tables</div>
        <div class="section-text">
        Les jointures permettent d’enrichir les transactions avec les informations clients
        et produits. Cette étape transforme plusieurs sources en un dataset final cohérent.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="info-box">
    Jointures réalisées : transactions_clean + clients_clean via client_id,
    puis ajout de products_clean via product_id.
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    col1.metric("Lignes dataset final", df_final.shape[0])
    col2.metric("Colonnes dataset final", df_final.shape[1])

    st.subheader("Dataset final")
    st.dataframe(df_final.head(30), use_container_width=True)

    st.subheader("Valeurs manquantes après jointure")
    st.dataframe(missing_table(df_final), use_container_width=True)

# =====================================================
# PAGE 6 — KPI & VISUALISATIONS
# =====================================================

elif page == "KPI & Visualisations":

    st.markdown("""
    <div class="section-card">
        <div class="section-title">KPI & Visualisations</div>
        <div class="section-text">
        Cette section transforme le dataset final en indicateurs lisibles pour les équipes métier.
        L’objectif est de suivre l’activité, les volumes, les statuts et les alertes réglementaires.
        </div>
    </div>
    """, unsafe_allow_html=True)

    total_transactions = df_final["transaction_id"].nunique()
    total_amount = df_final["amount"].sum()
    avg_amount = df_final["amount"].mean()
    review_count = df_final[df_final["regulatory_flag"] == "REVIEW"].shape[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Transactions", total_transactions)
    c2.metric("Montant total", f"{total_amount:,.2f}")
    c3.metric("Montant moyen", f"{avg_amount:,.2f}")
    c4.metric("Transactions REVIEW", review_count)

    st.subheader("Transactions par statut")
    status_df = df_final["status"].value_counts().reset_index()
    status_df.columns = ["status", "count"]

    fig_status = px.bar(
        status_df,
        x="status",
        y="count",
        title="Nombre de transactions par statut",
        color_discrete_sequence=["#2563EB"]
    )
    st.plotly_chart(fig_status, use_container_width=True)

    st.subheader("Montant total par devise")
    currency_df = df_final.groupby("currency", as_index=False)["amount"].sum()

    fig_currency = px.bar(
        currency_df,
        x="currency",
        y="amount",
        title="Montant total par devise",
        color_discrete_sequence=["#0F172A"]
    )
    st.plotly_chart(fig_currency, use_container_width=True)

    st.subheader("Montant total par desk")
    desk_df = df_final.groupby("desk", as_index=False)["amount"].sum()

    fig_desk = px.bar(
        desk_df,
        x="desk",
        y="amount",
        title="Montant total par desk",
        color_discrete_sequence=["#38BDF8"]
    )
    st.plotly_chart(fig_desk, use_container_width=True)

    st.subheader("Délai moyen de règlement")
    st.metric("Délai moyen", f"{df_final['settlement_delay'].mean():.2f} jours")

# =====================================================
# PAGE 7 — EXPORT POWER BI
# =====================================================

elif page == "Export Power BI":

    st.markdown("""
    <div class="section-card">
        <div class="section-title">Export Power BI</div>
        <div class="section-text">
        Après nettoyage et jointures, le dataset final peut être exporté pour poursuivre
        l’analyse dans Power BI avec une base propre, stable et exploitable.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.dataframe(df_final.head(30), use_container_width=True)

    csv = df_final.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Télécharger odin_final.csv",
        data=csv,
        file_name="odin_final.csv",
        mime="text/csv"
    )

    st.markdown("""
    <div class="success-box">
    Dataset final prêt pour Power BI. Cette base peut maintenant être utilisée pour construire
    des dashboards décisionnels plus avancés.
    </div>
    """, unsafe_allow_html=True)