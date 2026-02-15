"""Metric components for displaying KPIs."""
import streamlit as st


def render_metric_card(label: str, value: str, delta=None, icon="", delta_color="normal"):
    """Render a styled metric card."""
    
    # Create container with custom styling
    with st.container():
        col1, col2 = st.columns([1, 5])
        
        with col1:
            if icon:
                st.markdown(f"## {icon}")
        
        with col2:
            if delta:
                st.metric(
                    label=label,
                    value=value,
                    delta=delta,
                    delta_color=delta_color
                )
            else:
                st.metric(label=label, value=value)


def render_kpi_row(kpis: list):
    """Render a row of KPIs.
    
    Args:
        kpis: List of dicts with keys: label, value, delta, icon
    """
    cols = st.columns(len(kpis))
    
    for i, kpi in enumerate(kpis):
        with cols[i]:
            render_metric_card(
                label=kpi.get('label', ''),
                value=kpi.get('value', ''),
                delta=kpi.get('delta'),
                icon=kpi.get('icon', ''),
                delta_color=kpi.get('delta_color', 'normal')
            )
