"""Transactions Management Page - CRUD operations on transactions."""
import streamlit as st
from datetime import datetime, timedelta
from pathlib import Path
import sys
import pandas as pd

project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.ui.utils.session import init_session_state, trigger_refresh
from src.ui.components.sidebar import render_sidebar

st.set_page_config(
    page_title="Gestion des Transactions",
    page_icon="📋",
    layout="wide"
)

init_session_state()
services = render_sidebar()


def main():
    """Transaction management page."""
    
    st.title("📋 Gestion des Transactions")
    st.markdown("Rechercher, modifier, supprimer et recatégoriser vos transactions")
    st.markdown("---")
    
    transaction_service = services['transaction_service']
    
    # Filters section
    st.subheader("🔍 Filtres de Recherche")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        start_date = st.date_input(
            "Date de début",
            datetime.now().date() - timedelta(days=90),
            key="txn_start"
        )
    
    with col2:
        end_date = st.date_input(
            "Date de fin",
            datetime.now().date(),
            key="txn_end"
        )
    
    # Get categories
    all_categories = transaction_service.get_all_categories()
    
    with col3:
        category_filter = st.selectbox(
            "Catégorie",
            ["Toutes"] + all_categories,
            key="txn_category"
        )
    
    with col4:
        bank_filter = st.selectbox(
            "Banque",
            ["Toutes", "Banxo", "Boursobank"],
            key="txn_bank"
        )
    
    col5, col6 = st.columns([3, 1])
    
    with col5:
        search_text = st.text_input(
            "Rechercher (libellé)",
            placeholder="Ex: restaurant, uber, salaire...",
            key="txn_search"
        )
    
    with col6:
        st.write("")  # Spacing
        st.write("")  # Spacing
        if st.button("🔄 Actualiser", use_container_width=True):
            trigger_refresh()
            st.rerun()
    
    st.markdown("---")
    
    # Get transactions
    transactions = transaction_service.get_all_transactions(
        start_date=start_date,
        end_date=end_date,
        category=None if category_filter == "Toutes" else category_filter,
        bank_source=None if bank_filter == "Toutes" else bank_filter.lower()
    )
    
    # Apply text search filter
    if search_text:
        search_lower = search_text.lower()
        transactions = [
            t for t in transactions
            if search_lower in (t.label or "").lower() or search_lower in (t.simplified_label or "").lower()
        ]
    
    # Display count
    st.subheader(f"📊 {len(transactions)} transaction(s) trouvée(s)")
    
    if not transactions:
        st.info("Aucune transaction ne correspond aux critères de recherche")
        return
    
    # Create dataframe for display
    df_display = pd.DataFrame([{
        'ID': t.id,
        'Date': t.date,
        'Libellé': t.simplified_label or t.label,
        'Catégorie': t.category,
        'Type': '💰 Crédit' if t.transaction_type.value == 'credit' else '💸 Débit',
        'Montant': float(t.signed_amount),
        'Banque': t.bank_source.value.capitalize()
    } for t in transactions])
    
    # Sort by date descending
    df_display = df_display.sort_values('Date', ascending=False)
    
    # Display table with selection
    st.dataframe(
        df_display,
        column_config={
            "ID": st.column_config.NumberColumn("ID", width="small"),
            "Date": st.column_config.DateColumn("Date", format="DD/MM/YYYY", width="small"),
            "Libellé": st.column_config.TextColumn("Libellé", width="large"),
            "Catégorie": st.column_config.TextColumn("Catégorie", width="medium"),
            "Type": st.column_config.TextColumn("Type", width="small"),
            "Montant": st.column_config.NumberColumn(
                "Montant",
                format="€%.2f",
                width="small"
            ),
            "Banque": st.column_config.TextColumn("Banque", width="small"),
        },
        hide_index=True,
        use_container_width=True,
        height=400
    )
    
    # Download button
    csv = df_display.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Télécharger en CSV",
        data=csv,
        file_name=f"transactions_{start_date}_{end_date}.csv",
        mime="text/csv"
    )
    
    st.markdown("---")
    
    # Actions section
    st.subheader("⚙️ Actions sur les Transactions")
    
    tab1, tab2, tab3 = st.tabs(["🏷️ Recatégoriser", "✏️ Modifier", "🗑️ Supprimer"])
    
    with tab1:
        st.write("Recatégoriser une ou plusieurs transactions")
        
        col1, col2, col3 = st.columns([2, 2, 1])
        
        with col1:
            txn_id_recat = st.number_input(
                "ID de la transaction",
                min_value=1,
                step=1,
                key="recat_id"
            )
        
        with col2:
            new_category = st.selectbox(
                "Nouvelle catégorie",
                all_categories,
                key="recat_category"
            )
        
        with col3:
            st.write("")
            st.write("")
            if st.button("🏷️ Recatégoriser", type="primary", use_container_width=True):
                try:
                    transaction_service.recategorize_transaction(txn_id_recat, new_category)
                    st.success(f"✅ Transaction {txn_id_recat} recatégorisée en '{new_category}'")
                    trigger_refresh()
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Erreur: {str(e)}")
    
    with tab2:
        st.write("Modifier les détails d'une transaction")
        st.info("⚠️ Fonctionnalité à venir - Contactez l'administrateur pour des modifications complexes")
        
        # Show transaction details for reference
        txn_id_edit = st.number_input(
            "ID de la transaction à consulter",
            min_value=1,
            step=1,
            key="edit_id"
        )
        
        if st.button("🔍 Afficher les détails"):
            txn = transaction_service.get_transaction(txn_id_edit)
            if txn:
                st.json({
                    "ID": txn.id,
                    "Date": str(txn.date),
                    "Libellé": txn.label,
                    "Libellé simplifié": txn.simplified_label,
                    "Catégorie": txn.category,
                    "Sous-catégorie": txn.subcategory,
                    "Montant": str(txn.amount),
                    "Type": txn.transaction_type.value,
                    "Banque": txn.bank_source.value
                })
            else:
                st.error("Transaction non trouvée")
    
    with tab3:
        st.write("Supprimer définitivement une transaction")
        st.warning("⚠️ Cette action est irréversible!")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            txn_id_delete = st.number_input(
                "ID de la transaction à supprimer",
                min_value=1,
                step=1,
                key="delete_id"
            )
        
        with col2:
            st.write("")
            st.write("")
            if st.button("🗑️ Supprimer", type="secondary", use_container_width=True):
                # Show confirmation
                if st.session_state.get('confirm_delete') != txn_id_delete:
                    st.session_state.confirm_delete = txn_id_delete
                    st.warning("⚠️ Cliquez à nouveau pour confirmer la suppression")
                    st.rerun()
                else:
                    try:
                        success = transaction_service.delete_transaction(txn_id_delete)
                        if success:
                            st.success(f"✅ Transaction {txn_id_delete} supprimée")
                            st.session_state.confirm_delete = None
                            trigger_refresh()
                            st.rerun()
                        else:
                            st.error("❌ Transaction non trouvée")
                    except Exception as e:
                        st.error(f"❌ Erreur: {str(e)}")
    
    st.markdown("---")
    
    # Summary statistics
    st.subheader("📊 Statistiques sur la Sélection")
    
    col1, col2, col3, col4 = st.columns(4)
    
    income_txns = [t for t in transactions if t.transaction_type.value == 'credit']
    expense_txns = [t for t in transactions if t.transaction_type.value == 'debit']
    
    total_income = sum(float(t.amount) for t in income_txns)
    total_expenses = sum(float(t.amount) for t in expense_txns)
    
    with col1:
        st.metric("Revenus", f"€{total_income:,.2f}")
    
    with col2:
        st.metric("Dépenses", f"€{total_expenses:,.2f}")
    
    with col3:
        st.metric("Solde Net", f"€{total_income - total_expenses:,.2f}")
    
    with col4:
        st.metric("Catégories Uniques", len(set(t.category for t in transactions)))


if __name__ == "__main__":
    main()
