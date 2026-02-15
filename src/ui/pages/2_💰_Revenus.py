"""Income Analysis Page - Track and analyze income sources."""
import streamlit as st
from datetime import datetime, timedelta
from pathlib import Path
import sys
import pandas as pd
import plotly.graph_objects as go

project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.ui.utils.session import init_session_state
from src.ui.components.sidebar import render_sidebar

st.set_page_config(
    page_title="Analyse des Revenus",
    page_icon="💰",
    layout="wide"
)

init_session_state()
services = render_sidebar()


def main():
    """Income analysis page."""
    
    st.title("💰 Analyse des Revenus")
    st.markdown("Suivi et analyse de vos sources de revenus")
    st.markdown("---")
    
    # Period selector
    col1, col2 = st.columns([2, 8])
    
    with col1:
        period = st.selectbox(
            "Période",
            ["30 jours", "90 jours", "6 mois", "12 mois", "Année en cours"],
            key="inc_period"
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
    
    # Get all transactions
    transactions = transaction_service.get_all_transactions(
        start_date=start_date,
        end_date=end_date
    )
    
    # Filter only income (credits)
    income_transactions = [t for t in transactions if t.transaction_type.value == 'credit']
    
    # KPIs
    st.subheader("📊 Vue d'ensemble des Revenus")
    
    total_income = sum(t.amount for t in income_transactions)
    months_count = max(1, (end_date - start_date).days / 30)
    monthly_avg = total_income / months_count
    
    # Count unique income sources
    income_sources = set(t.simplified_label or t.label for t in income_transactions)
    
    kpi_cols = st.columns(4)
    
    with kpi_cols[0]:
        st.metric("Revenus Totaux", f"€{float(total_income):,.2f}")
    
    with kpi_cols[1]:
        st.metric("Nombre de Transactions", f"{len(income_transactions):,}")
    
    with kpi_cols[2]:
        st.metric("Revenu Mensuel Moyen", f"€{float(monthly_avg):,.2f}")
    
    with kpi_cols[3]:
        st.metric("Sources de Revenus", len(income_sources))
    
    st.markdown("---")
    
    # Main content
    col_left, col_right = st.columns([7, 5])
    
    with col_left:
        # Monthly income evolution
        st.subheader("📈 Évolution Mensuelle des Revenus")
        
        if income_transactions:
            df_income = pd.DataFrame([{
                'date': t.date,
                'amount': float(t.amount),
                'source': t.simplified_label or t.label
            } for t in income_transactions])
            
            df_income['month'] = pd.to_datetime(df_income['date']).dt.to_period('M').astype(str)
            monthly_income = df_income.groupby('month')['amount'].sum().reset_index()
            
            # Calculate trend
            if len(monthly_income) > 1:
                trend = (monthly_income['amount'].iloc[-1] - monthly_income['amount'].iloc[0]) / monthly_income['amount'].iloc[0] * 100
                trend_text = f"{'📈' if trend > 0 else '📉'} {abs(trend):.1f}% vs premier mois"
            else:
                trend_text = "Pas assez de données pour calculer la tendance"
            
            st.caption(trend_text)
            
            # Chart
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                x=monthly_income['month'],
                y=monthly_income['amount'],
                marker_color='#2ecc71',
                text=monthly_income['amount'].apply(lambda x: f'€{x:,.0f}'),
                textposition='outside',
                name='Revenus'
            ))
            
            # Add average line
            avg_line = monthly_income['amount'].mean()
            fig.add_hline(
                y=avg_line,
                line_dash="dash",
                line_color="red",
                annotation_text=f"Moyenne: €{avg_line:,.0f}"
            )
            
            fig.update_layout(
                xaxis_title='Mois',
                yaxis_title='Revenus (€)',
                height=400,
                showlegend=False
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Aucune transaction de revenu trouvée")
        
        # Income by source
        st.subheader("🏢 Revenus par Source")
        
        if income_transactions:
            source_income = df_income.groupby('source')['amount'].sum().sort_values(ascending=False)
            
            fig = go.Figure(go.Bar(
                x=source_income.values,
                y=source_income.index,
                orientation='h',
                marker_color='#3498db',
                text=source_income.apply(lambda x: f'€{x:,.0f}'),
                textposition='outside'
            ))
            
            fig.update_layout(
                xaxis_title='Montant Total (€)',
                yaxis_title='Source',
                height=max(300, len(source_income) * 40),
                showlegend=False
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    with col_right:
        # Income distribution pie chart
        st.subheader("🎯 Répartition des Revenus")
        
        if income_transactions and len(income_sources) > 1:
            import plotly.express as px
            
            source_data = df_income.groupby('source')['amount'].sum().reset_index()
            
            fig = px.pie(
                source_data,
                values='amount',
                names='source',
                hole=0.4,
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            
            fig.update_traces(
                textposition='inside',
                textinfo='percent+label',
                hovertemplate='<b>%{label}</b><br>€%{value:,.2f}<br>%{percent}<extra></extra>'
            )
            
            fig.update_layout(height=400)
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Une seule source de revenus détectée")
        
        # Statistics
        st.subheader("📊 Statistiques")
        
        if income_transactions:
            stats = {
                "Revenu Maximum": f"€{float(max(t.amount for t in income_transactions)):,.2f}",
                "Revenu Minimum": f"€{float(min(t.amount for t in income_transactions)):,.2f}",
                "Revenu Médian": f"€{float(pd.Series([float(t.amount) for t in income_transactions]).median()):,.2f}",
                "Écart-Type": f"€{float(pd.Series([float(t.amount) for t in income_transactions]).std()):,.2f}"
            }
            
            for label, value in stats.items():
                st.metric(label, value)
    
    st.markdown("---")
    
    # Detailed transactions
    st.subheader("📋 Détail des Transactions")
    
    if income_transactions:
        # Create dataframe
        df_detail = pd.DataFrame([{
            'Date': t.date,
            'Source': t.simplified_label or t.label,
            'Catégorie': t.category,
            'Montant': float(t.amount),
            'Banque': t.bank_source.value
        } for t in sorted(income_transactions, key=lambda x: x.date, reverse=True)])
        
        # Format amount
        df_detail['Montant'] = df_detail['Montant'].apply(lambda x: f"€{x:,.2f}")
        
        st.dataframe(
            df_detail,
            column_config={
                "Date": st.column_config.DateColumn("Date", format="DD/MM/YYYY"),
                "Source": st.column_config.TextColumn("Source", width="large"),
                "Catégorie": st.column_config.TextColumn("Catégorie", width="medium"),
                "Montant": st.column_config.TextColumn("Montant", width="small"),
                "Banque": st.column_config.TextColumn("Banque", width="small"),
            },
            hide_index=True,
            use_container_width=True,
            height=400
        )
        
        # Download button
        csv = df_detail.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Télécharger en CSV",
            data=csv,
            file_name=f"revenus_{start_date}_{end_date}.csv",
            mime="text/csv"
        )


if __name__ == "__main__":
    main()
