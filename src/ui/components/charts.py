"""Chart components for data visualization."""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta


def render_balance_evolution_chart(analytics_service, start_date, end_date):
    """Render balance evolution over time."""
    
    trends = analytics_service.get_monthly_trends()
    
    if not trends:
        st.info("Aucune donnée disponible pour cette période")
        return
    
    # Filter by date range
    df = pd.DataFrame(trends)
    df['month'] = pd.to_datetime(df['month'])
    df = df[(df['month'].dt.date >= start_date) & (df['month'].dt.date <= end_date)]
    
    if df.empty:
        st.info("Aucune donnée disponible pour cette période")
        return
    
    # Calculate cumulative balance
    df['cumulative_balance'] = df['net'].cumsum()
    
    # Create figure
    fig = go.Figure()
    
    # Add cumulative balance line
    fig.add_trace(go.Scatter(
        x=df['month'],
        y=df['cumulative_balance'],
        mode='lines+markers',
        name='Solde Cumulé',
        line=dict(color='#1f77b4', width=3),
        marker=dict(size=8),
        fill='tozeroy',
        fillcolor='rgba(31, 119, 180, 0.1)'
    ))
    
    # Add net balance bars
    fig.add_trace(go.Bar(
        x=df['month'],
        y=df['net'],
        name='Solde Net Mensuel',
        marker_color=['#2ecc71' if x >= 0 else '#e74c3c' for x in df['net']],
        opacity=0.6,
        yaxis='y2'
    ))
    
    # Update layout
    fig.update_layout(
        title='Évolution du Solde',
        xaxis_title='Mois',
        yaxis_title='Solde Cumulé (€)',
        yaxis2=dict(
            title='Solde Mensuel (€)',
            overlaying='y',
            side='right'
        ),
        hovermode='x unified',
        height=400,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_category_donut(expenses_by_category):
    """Render donut chart for category breakdown."""
    
    if not expenses_by_category:
        st.info("Aucune dépense pour cette période")
        return
    
    df = pd.DataFrame(expenses_by_category)
    
    # Take top 8 categories and group others
    if len(df) > 8:
        top_8 = df.head(8)
        others_sum = df.iloc[8:]['amount'].sum()
        if others_sum > 0:
            others_row = pd.DataFrame([{'category': 'Autres', 'amount': others_sum}])
            df = pd.concat([top_8, others_row], ignore_index=True)
        else:
            df = top_8
    
    # Create donut chart
    fig = px.pie(
        df,
        values='amount',
        names='category',
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>€%{value:,.2f}<br>%{percent}<extra></extra>'
    )
    
    fig.update_layout(
        showlegend=True,
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.1
        ),
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_monthly_comparison_chart(analytics_service):
    """Render monthly income vs expenses comparison."""
    
    trends = analytics_service.get_monthly_trends()
    
    if not trends:
        st.info("Aucune donnée disponible")
        return
    
    df = pd.DataFrame(trends)
    
    # Take last 12 months
    df = df.tail(12)
    
    fig = go.Figure()
    
    # Income bars
    fig.add_trace(go.Bar(
        x=df['month'],
        y=df['income'],
        name='Revenus',
        marker_color='#2ecc71',
        text=df['income'].apply(lambda x: f'€{x:,.0f}'),
        textposition='outside'
    ))
    
    # Expenses bars
    fig.add_trace(go.Bar(
        x=df['month'],
        y=df['expenses'],
        name='Dépenses',
        marker_color='#e74c3c',
        text=df['expenses'].apply(lambda x: f'€{x:,.0f}'),
        textposition='outside'
    ))
    
    # Net line
    fig.add_trace(go.Scatter(
        x=df['month'],
        y=df['net'],
        name='Solde Net',
        mode='lines+markers',
        line=dict(color='#3498db', width=3),
        marker=dict(size=10),
        yaxis='y2'
    ))
    
    fig.update_layout(
        title='Revenus vs Dépenses (12 derniers mois)',
        xaxis_title='Mois',
        yaxis_title='Montant (€)',
        yaxis2=dict(
            title='Solde Net (€)',
            overlaying='y',
            side='right'
        ),
        barmode='group',
        hovermode='x unified',
        height=400,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_category_trend_chart(df_transactions):
    """Render category spending trend over time."""
    
    if df_transactions.empty:
        st.info("Aucune donnée disponible")
        return
    
    # Group by month and category
    df_transactions['month'] = pd.to_datetime(df_transactions['date']).dt.to_period('M').astype(str)
    
    pivot = df_transactions.pivot_table(
        index='month',
        columns='category',
        values='amount',
        aggfunc='sum',
        fill_value=0
    )
    
    # Take top 5 categories by total
    top_categories = pivot.sum().nlargest(5).index
    pivot = pivot[top_categories]
    
    fig = go.Figure()
    
    for category in pivot.columns:
        fig.add_trace(go.Scatter(
            x=pivot.index,
            y=pivot[category],
            mode='lines+markers',
            name=category,
            line=dict(width=2),
            marker=dict(size=6)
        ))
    
    fig.update_layout(
        title='Évolution des Dépenses par Catégorie (Top 5)',
        xaxis_title='Mois',
        yaxis_title='Montant (€)',
        hovermode='x unified',
        height=400,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_heatmap_spending_patterns(df_transactions):
    """Render heatmap of spending patterns by day of week and hour."""
    
    if df_transactions.empty:
        st.info("Aucune donnée disponible")
        return
    
    # Extract day of week and create weekly heatmap
    df_transactions['weekday'] = pd.to_datetime(df_transactions['date']).dt.day_name()
    df_transactions['week'] = pd.to_datetime(df_transactions['date']).dt.isocalendar().week
    
    # Aggregate by weekday
    weekday_spending = df_transactions.groupby('weekday')['amount'].sum().reindex([
        'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'
    ])
    
    fig = go.Figure(data=go.Bar(
        x=weekday_spending.index,
        y=weekday_spending.values,
        marker_color=['#3498db', '#3498db', '#3498db', '#3498db', '#3498db', '#e74c3c', '#e74c3c'],
        text=weekday_spending.apply(lambda x: f'€{x:,.0f}'),
        textposition='outside'
    ))
    
    fig.update_layout(
        title='Dépenses par Jour de la Semaine',
        xaxis_title='Jour',
        yaxis_title='Montant Total (€)',
        height=400,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)
