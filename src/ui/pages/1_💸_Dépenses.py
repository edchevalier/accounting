"""Expenses Analysis Page - Deep dive into spending patterns."""
import streamlit as st
from datetime import datetime, timedelta
from pathlib import Path
import sys
import pandas as pd

project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.ui.utils.session import init_session_state
from src.ui.components.sidebar import render_sidebar
from src.ui.components.charts import (
    render_category_trend_chart,
    render_heatmap_spending_patterns,
    render_category_donut
)

st.set_page_config(
    page_title="Analyse des Dépenses",
    page_icon="💸",
    layout="wide"
)

init_session_state()
services = render_sidebar()


def main():
    """Expenses analysis page."""
    
    st.title("💸 Analyse des Dépenses")
    st.markdown("Analyse approfondie de vos habitudes de dépenses")
    st.markdown("---")
    
    # Filters
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        period = st.selectbox(
            "Période",
            ["30 jours", "90 jours", "6 mois", "12 mois", "Année en cours"],
            key="exp_period"
        )
    
    # Calculate dates
    end_date = datetime.now().date()
    if period == "30 jours":
        start_date = end_date - timedelta(days=30)
    elif period == "90 jours":
        start_date = end_date - timedelta(days=90)
    elif period == "6 mois":
        start_date = end_date - timedelta(days=180)
    elif period == "12 mois":
        start_date = end_date - timedelta(days=365)
    else:
        start_date = datetime(end_date.year, 1, 1).date()
    
    # Get services
    transaction_service = services['transaction_service']
    analytics = services['analytics_service']
    
    # Get all categories
    all_categories = transaction_service.get_all_categories()
    
    with col2:
        category_filter = st.selectbox(
            "Catégorie",
            ["Toutes"] + all_categories,
            key="exp_category"
        )
    
    with col3:
        bank_filter = st.selectbox(
            "Banque",
            ["Toutes", "Banxo", "Boursobank"],
            key="exp_bank"
        )
    
    # Get transactions
    transactions = transaction_service.get_all_transactions(
        start_date=start_date,
        end_date=end_date,
        category=None if category_filter == "Toutes" else category_filter,
        bank_source=None if bank_filter == "Toutes" else bank_filter.lower()
    )
    
    # Filter only expenses (debits)
    expense_transactions = [t for t in transactions if t.transaction_type.value == 'debit']
    
    # KPIs
    st.subheader("📊 Vue d'ensemble des Dépenses")
    
    total_expenses = sum(t.amount for t in expense_transactions)
    avg_transaction = total_expenses / len(expense_transactions) if expense_transactions else 0
    days_count = (end_date - start_date).days + 1
    daily_avg = total_expenses / days_count if days_count > 0 else 0
    
    kpi_cols = st.columns(4)
    
    with kpi_cols[0]:
        st.metric("Dépenses Totales", f"€{float(total_expenses):,.2f}")
    
    with kpi_cols[1]:
        st.metric("Nombre de Transactions", f"{len(expense_transactions):,}")
    
    with kpi_cols[2]:
        st.metric("Transaction Moyenne", f"€{float(avg_transaction):,.2f}")
    
    with kpi_cols[3]:
        st.metric("Dépense Quotidienne", f"€{float(daily_avg):,.2f}")
    
    st.markdown("---")
    
    # Main content
    col_left, col_right = st.columns([6, 4])
    
    with col_left:
        # Category trend
        st.subheader("📈 Évolution par Catégorie")
        
        if expense_transactions:
            df_exp = pd.DataFrame([{
                'date': t.date,
                'category': t.category,
                'amount': float(t.amount)
            } for t in expense_transactions])
            
            render_category_trend_chart(df_exp)
        else:
            st.info("Aucune transaction trouvée")
        
        # Spending patterns
        st.subheader("📅 Patterns de Dépenses")
        if expense_transactions:
            render_heatmap_spending_patterns(df_exp)
        else:
            st.info("Aucune donnée disponible")
    
    with col_right:
        # Category breakdown
        st.subheader("🎯 Répartition par Catégorie")
        
        expenses_by_cat = analytics.get_expenses_by_category(start_date, end_date)
        render_category_donut(expenses_by_cat)
        
        # Top categories table
        st.subheader("📋 Top Catégories")
        
        if expenses_by_cat:
            df_cat = pd.DataFrame(expenses_by_cat)
            df_cat['percentage'] = (df_cat['amount'] / df_cat['amount'].sum() * 100).round(1)
            df_cat['amount'] = df_cat['amount'].apply(lambda x: f"€{x:,.2f}")
            df_cat['percentage'] = df_cat['percentage'].apply(lambda x: f"{x}%")
            
            st.dataframe(
                df_cat,
                column_config={
                    "category": st.column_config.TextColumn("Catégorie", width="medium"),
                    "amount": st.column_config.TextColumn("Montant", width="small"),
                    "percentage": st.column_config.TextColumn("%", width="small"),
                },
                hide_index=True,
                use_container_width=True
            )
    
    st.markdown("---")
    
    # Detailed breakdown
    st.subheader("🔍 Détail des Dépenses")
    
    # Group by category with details
    if expense_transactions:
        category_details = {}
        for t in expense_transactions:
            cat = t.category
            if cat not in category_details:
                category_details[cat] = []
            category_details[cat].append(t)
        
        # Display as expandable sections
        for category, txns in sorted(category_details.items(), key=lambda x: sum(t.amount for t in x[1]), reverse=True):
            total_cat = sum(t.amount for t in txns)
            
            with st.expander(f"**{category}** - €{float(total_cat):,.2f} ({len(txns)} transactions)"):
                # Show top transactions in this category
                top_txns = sorted(txns, key=lambda x: x.amount, reverse=True)[:10]
                
                df_detail = pd.DataFrame([{
                    'Date': t.date,
                    'Label': t.simplified_label or t.label,
                    'Montant': f"€{float(t.amount):,.2f}",
                    'Banque': t.bank_source.value
                } for t in top_txns])
                
                st.dataframe(df_detail, hide_index=True, use_container_width=True)
                
                if len(txns) > 10:
                    st.caption(f"... et {len(txns) - 10} autres transactions")


if __name__ == "__main__":
    main()
