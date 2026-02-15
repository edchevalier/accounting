"""Sidebar component with navigation and filters."""
import streamlit as st
from pathlib import Path
import sys

project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.infrastructure.database.connection import get_database
from src.infrastructure.database.repository import PostgresTransactionRepository
from src.services.transaction_service import TransactionService
from src.services.analytics_service import AnalyticsService
from src.services.import_service import ImportService


@st.cache_resource
def get_services():
    """Initialize and cache services."""
    db = get_database()
    repo = PostgresTransactionRepository(db)
    return {
        'transaction_service': TransactionService(repo),
        'analytics_service': AnalyticsService(repo),
        'import_service': ImportService(repo)
    }


def render_sidebar():
    """Render sidebar with branding and info."""
    
    with st.sidebar:
        st.title("💰 Accounting")
        st.caption("Personal Finance BI Dashboard")
        
        st.markdown("---")
        
        # Quick stats in sidebar
        services = get_services()
        transaction_service = services['transaction_service']
        
        total_count = transaction_service.get_total_count()
        
        st.metric("Total Transactions", f"{total_count:,}")
        
        st.markdown("---")
        
        # Navigation info
        st.subheader("📍 Navigation")
        st.markdown("""
        - **Home** : Dashboard exécutif
        - **Dépenses** : Analyse détaillée
        - **Revenus** : Suivi des revenus
        - **Transactions** : Gestion CRUD
        - **Import** : Import CSV
        """)
        
        st.markdown("---")
        
        # Footer
        st.caption("v1.0.0 | 2026")
    
    return services
