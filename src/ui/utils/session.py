"""Session state management utilities."""
import streamlit as st
from datetime import datetime, timedelta


def init_session_state():
    """Initialize session state variables."""
    
    # Date filters
    if 'start_date' not in st.session_state:
        st.session_state.start_date = datetime.now().date() - timedelta(days=90)
    
    if 'end_date' not in st.session_state:
        st.session_state.end_date = datetime.now().date()
    
    # Filters
    if 'selected_category' not in st.session_state:
        st.session_state.selected_category = "All"
    
    if 'selected_bank' not in st.session_state:
        st.session_state.selected_bank = "All"
    
    # Refresh trigger
    if 'refresh_trigger' not in st.session_state:
        st.session_state.refresh_trigger = 0


def trigger_refresh():
    """Trigger data refresh."""
    st.session_state.refresh_trigger += 1
