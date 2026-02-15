"""Main Streamlit application - Executive Dashboard."""
import streamlit as st
from datetime import datetime, timedelta
from pathlib import Path
import sys

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Page configuration
st.set_page_config(
    page_title="Accounting - Personal Finance BI",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "Personal Finance Business Intelligence Dashboard"
    }
)

# Import after st.set_page_config
from src.ui.utils.session import init_session_state
from src.ui.components.sidebar import render_sidebar
from src.ui.components.metrics import render_kpi_row, render_metric_card
from src.ui.components.charts import (
    render_balance_evolution_chart,
    render_category_donut,
    render_monthly_comparison_chart
)

# Initialize session state
init_session_state()

# Render sidebar
services = render_sidebar()


def main():
    """Executive Dashboard - Vue d'ensemble."""
    
    # Header
    st.title("📊 Dashboard Exécutif")
    st.markdown("---")
    
    # Date range selector
    col1, col2, col3, _ = st.columns([2, 2, 2, 6])
    
    with col1:
        period = st.selectbox(
            "Période",
            ["30 derniers jours", "90 derniers jours", "6 derniers mois", "12 derniers mois", "Année en cours", "Personnalisée"],
            key="period_selector"
        )
    
    # Calculate date range based on period
    end_date = datetime.now().date()
    
    if period == "30 derniers jours":
        start_date = end_date - timedelta(days=30)
    elif period == "90 derniers jours":
        start_date = end_date - timedelta(days=90)
    elif period == "6 derniers mois":
        start_date = end_date - timedelta(days=180)
    elif period == "12 derniers mois":
        start_date = end_date - timedelta(days=365)
    elif period == "Année en cours":
        start_date = datetime(end_date.year, 1, 1).date()
    else:  # Personnalisée
        with col2:
            start_date = st.date_input("Du", end_date - timedelta(days=90))
        with col3:
            end_date = st.date_input("Au", end_date)
    
    # Store in session state
    st.session_state.start_date = start_date
    st.session_state.end_date = end_date
    
    # Get data
    analytics = services['analytics_service']
    summary = analytics.get_balance_summary(start_date, end_date)
    
    # KPI Row
    st.subheader("📈 Indicateurs Clés")
    
    kpi_cols = st.columns(4)
    
    with kpi_cols[0]:
        render_metric_card(
            label="Revenus Totaux",
            value=f"€{summary['total_income']:,.2f}",
            delta=None,
            icon="💰"
        )
    
    with kpi_cols[1]:
        render_metric_card(
            label="Dépenses Totales",
            value=f"€{summary['total_expenses']:,.2f}",
            delta=None,
            icon="💸"
        )
    
    with kpi_cols[2]:
        net_balance = summary['net_balance']
        delta_color = "normal" if net_balance >= 0 else "inverse"
        render_metric_card(
            label="Solde Net",
            value=f"€{net_balance:,.2f}",
            delta=None,
            icon="📊",
            delta_color=delta_color
        )
    
    with kpi_cols[3]:
        savings_rate = (summary['net_balance'] / summary['total_income'] * 100) if summary['total_income'] > 0 else 0
        render_metric_card(
            label="Taux d'Épargne",
            value=f"{savings_rate:.1f}%",
            delta=None,
            icon="🎯"
        )
    
    st.markdown("---")
    
    # Main content - 2 columns
    col_left, col_right = st.columns([6, 4])
    
    with col_left:
        # Balance evolution chart
        st.subheader("💹 Évolution du Solde")
        render_balance_evolution_chart(analytics, start_date, end_date)
        
        # Monthly comparison
        st.subheader("📅 Comparaison Mensuelle")
        render_monthly_comparison_chart(analytics)
    
    with col_right:
        # Category breakdown
        st.subheader("🎯 Répartition des Dépenses")
        expenses_by_cat = analytics.get_expenses_by_category(start_date, end_date)
        render_category_donut(expenses_by_cat)
        
        # Top merchants
        st.subheader("🏪 Top 10 Marchands")
        top_merchants = analytics.get_top_merchants(limit=10, start_date=start_date, end_date=end_date)
        
        if top_merchants:
            import pandas as pd
            df = pd.DataFrame(top_merchants)
            df['total'] = df['total'].apply(lambda x: f"€{x:,.2f}")
            st.dataframe(
                df,
                column_config={
                    "merchant": st.column_config.TextColumn("Marchand", width="medium"),
                    "total": st.column_config.TextColumn("Montant", width="small"),
                },
                hide_index=True,
                use_container_width=True
            )
        else:
            st.info("Aucune donnée disponible")
    
    st.markdown("---")
    
    # Bottom section - Quick stats
    st.subheader("📊 Statistiques Rapides")
    
    stat_cols = st.columns(4)
    
    # Average daily spending
    days_in_period = (end_date - start_date).days + 1
    avg_daily_spending = summary['total_expenses'] / days_in_period if days_in_period > 0 else 0
    
    with stat_cols[0]:
        st.metric(
            "Dépense Quotidienne Moyenne",
            f"€{avg_daily_spending:.2f}"
        )
    
    with stat_cols[1]:
        st.metric(
            "Nombre de Transactions",
            f"{summary['transaction_count']:,}"
        )
    
    with stat_cols[2]:
        avg_transaction = summary['total_expenses'] / summary['transaction_count'] if summary['transaction_count'] > 0 else 0
        st.metric(
            "Transaction Moyenne",
            f"€{avg_transaction:.2f}"
        )
    
    with stat_cols[3]:
        # Get categories count
        transaction_service = services['transaction_service']
        categories = transaction_service.get_all_categories()
        st.metric(
            "Catégories Actives",
            len(categories)
        )


if __name__ == "__main__":
    main()
