"""Import and Configuration Page - CSV import and settings."""
import streamlit as st
from pathlib import Path
import sys
import pandas as pd
import tempfile

project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.ui.utils.session import init_session_state, trigger_refresh
from src.ui.components.sidebar import render_sidebar
from src.services.import_service import BankType

st.set_page_config(
    page_title="Import & Configuration",
    page_icon="📁",
    layout="wide"
)

init_session_state()
services = render_sidebar()


def main():
    """Import and configuration page."""
    
    st.title("📁 Import & Configuration")
    st.markdown("Importer vos données bancaires et configurer l'application")
    st.markdown("---")
    
    # Tabs for different sections
    tab1, tab2, tab3 = st.tabs(["📤 Import CSV", "⚙️ Configuration", "📊 Statistiques"])
    
    with tab1:
        render_import_section()
    
    with tab2:
        render_configuration_section()
    
    with tab3:
        render_statistics_section()


def render_import_section():
    """Render CSV import section."""
    
    st.subheader("📤 Importer des Transactions depuis CSV")
    
    import_service = services['import_service']
    
    # Bank selection
    col1, col2 = st.columns([1, 2])
    
    with col1:
        bank = st.selectbox(
            "Sélectionner votre banque",
            ["Banxo", "Boursobank"],
            key="import_bank"
        )
    
    st.markdown("---")
    
    # Info about CSV format
    with st.expander("ℹ️ Format CSV attendu"):
        if bank == "Banxo":
            st.markdown("""
            **Format Banxo:**
            - Délimiteur: `;` (point-virgule)
            - Colonnes requises:
              - Date de comptabilisation
              - Libelle simplifie
              - Libelle operation
              - Type operation
              - Categorie
              - Debit / Credit
              - Date operation
              - Date de valeur
            
            **Exemple:**
            ```
            Date de comptabilisation;Libelle simplifie;...;Debit;Credit;...
            01/10/2024;RESTAURANT;...;-15.00;;...
            ```
            """)
        else:
            st.markdown("""
            **Format Boursobank:**
            - Délimiteur: `;` (point-virgule)
            - Colonnes requises:
              - dateOp
              - dateVal
              - label
              - category
              - amount
            
            **Exemple:**
            ```
            dateOp;dateVal;label;category;amount
            15/01/2024;15/01/2024;VIREMENT SALAIRE;Revenus;2500.00
            ```
            """)
    
    # File upload
    uploaded_file = st.file_uploader(
        "Choisir un fichier CSV",
        type=['csv'],
        key="csv_upload",
        help="Sélectionnez votre fichier d'export bancaire au format CSV"
    )
    
    if uploaded_file is not None:
        # Show file info
        st.info(f"📄 Fichier: {uploaded_file.name} ({uploaded_file.size / 1024:.1f} KB)")
        
        # Preview section
        st.subheader("👀 Aperçu du fichier")
        
        try:
            # Save temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                tmp_path = Path(tmp_file.name)
            
            # Preview
            try:
                df_preview = pd.read_csv(tmp_path, delimiter=';', nrows=10)
                st.dataframe(df_preview, use_container_width=True)
                st.caption(f"Affichage des 10 premières lignes sur {len(pd.read_csv(tmp_path, delimiter=';'))} lignes totales")
            except Exception as e:
                st.warning(f"Impossible de prévisualiser le fichier: {e}")
                st.info("Le fichier sera quand même traité lors de l'import")
            
            # Import button
            col1, col2, col3 = st.columns([1, 1, 2])
            
            with col1:
                if st.button("🚀 Importer les Transactions", type="primary", use_container_width=True):
                    with st.spinner("Import en cours..."):
                        try:
                            bank_type = BankType.BANXO if bank == "Banxo" else BankType.BOURSOBANK
                            transactions = import_service.import_csv(tmp_path, bank_type)
                            
                            st.success(f"✅ {len(transactions)} transactions importées avec succès!")
                            
                            # Show summary
                            if transactions:
                                total_amount = sum(float(t.signed_amount) for t in transactions)
                                income = sum(float(t.amount) for t in transactions if t.transaction_type.value == 'credit')
                                expenses = sum(float(t.amount) for t in transactions if t.transaction_type.value == 'debit')
                                
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.metric("Revenus", f"€{income:,.2f}")
                                with col2:
                                    st.metric("Dépenses", f"€{expenses:,.2f}")
                                with col3:
                                    st.metric("Solde Net", f"€{total_amount:,.2f}")
                                
                                # Show sample
                                st.write("**Échantillon des transactions importées:**")
                                sample_data = pd.DataFrame([{
                                    'Date': t.date,
                                    'Libellé': t.simplified_label or t.label,
                                    'Catégorie': t.category,
                                    'Montant': float(t.signed_amount)
                                } for t in transactions[:5]])
                                st.dataframe(sample_data, hide_index=True)
                            
                            trigger_refresh()
                        
                        except Exception as e:
                            st.error(f"❌ Erreur lors de l'import: {str(e)}")
                            with st.expander("Détails de l'erreur"):
                                import traceback
                                st.code(traceback.format_exc())
            
            with col2:
                if st.button("🗑️ Annuler", use_container_width=True):
                    st.rerun()
        
        except Exception as e:
            st.error(f"Erreur lors du traitement du fichier: {e}")


def render_configuration_section():
    """Render configuration section."""
    
    st.subheader("⚙️ Configuration de l'Application")
    
    st.info("🚧 Section en cours de développement")
    
    # Database info
    with st.expander("🗄️ Informations Base de Données"):
        st.write("Configuration PostgreSQL:")
        st.code("""
        Host: localhost
        Port: 5432
        Database: accounting
        User: accounting_user
        """)
        
        if st.button("🔌 Tester la Connexion"):
            try:
                from src.infrastructure.database.connection import get_database
                db = get_database()
                db.connect()
                st.success("✅ Connexion réussie!")
            except Exception as e:
                st.error(f"❌ Erreur de connexion: {e}")
    
    # Category management
    with st.expander("🏷️ Gestion des Catégories"):
        transaction_service = services['transaction_service']
        categories = transaction_service.get_all_categories()
        
        st.write(f"**{len(categories)} catégories actives:**")
        
        # Display in columns
        cols = st.columns(3)
        for i, cat in enumerate(sorted(categories)):
            with cols[i % 3]:
                st.write(f"• {cat}")
        
        st.info("💡 Pour modifier les catégories, utilisez la page 'Transactions' pour recatégoriser")
    
    # Export options
    with st.expander("📥 Options d'Export"):
        st.write("Format d'export des données:")
        
        export_format = st.radio(
            "Choisir le format",
            ["CSV", "Excel", "JSON"],
            key="export_format"
        )
        
        st.info(f"📄 Format sélectionné: {export_format}")
        st.caption("Les exports utilisent ce format dans toute l'application")


def render_statistics_section():
    """Render database statistics section."""
    
    st.subheader("📊 Statistiques de la Base de Données")
    
    transaction_service = services['transaction_service']
    analytics = services['analytics_service']
    
    # Overall stats
    total_txns = transaction_service.get_total_count()
    all_txns = transaction_service.get_all_transactions()
    
    if not all_txns:
        st.warning("⚠️ Aucune transaction dans la base de données. Commencez par importer vos données CSV.")
        return
    
    # Calculate stats
    income_txns = [t for t in all_txns if t.transaction_type.value == 'credit']
    expense_txns = [t for t in all_txns if t.transaction_type.value == 'debit']
    
    # KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Transactions", f"{total_txns:,}")
    
    with col2:
        st.metric("Transactions de Revenus", f"{len(income_txns):,}")
    
    with col3:
        st.metric("Transactions de Dépenses", f"{len(expense_txns):,}")
    
    with col4:
        categories = transaction_service.get_all_categories()
        st.metric("Catégories", len(categories))
    
    st.markdown("---")
    
    # Date range
    dates = [t.date for t in all_txns if t.date]
    if dates:
        min_date = min(dates)
        max_date = max(dates)
        
        st.subheader("📅 Période Couverte")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Première Transaction", min_date.strftime("%d/%m/%Y"))
        
        with col2:
            st.metric("Dernière Transaction", max_date.strftime("%d/%m/%Y"))
        
        with col3:
            days_span = (max_date - min_date).days
            st.metric("Jours Couverts", f"{days_span:,}")
    
    st.markdown("---")
    
    # Bank distribution
    st.subheader("🏦 Répartition par Banque")
    
    bank_counts = {}
    for t in all_txns:
        bank = t.bank_source.value
        bank_counts[bank] = bank_counts.get(bank, 0) + 1
    
    col1, col2 = st.columns(2)
    
    for i, (bank, count) in enumerate(bank_counts.items()):
        with col1 if i % 2 == 0 else col2:
            percentage = (count / total_txns * 100) if total_txns > 0 else 0
            st.metric(
                bank.capitalize(),
                f"{count:,} transactions",
                f"{percentage:.1f}%"
            )
    
    st.markdown("---")
    
    # Top categories
    st.subheader("🏆 Top 10 Catégories")
    
    category_counts = {}
    category_amounts = {}
    
    for t in expense_txns:
        cat = t.category
        category_counts[cat] = category_counts.get(cat, 0) + 1
        category_amounts[cat] = category_amounts.get(cat, 0) + float(t.amount)
    
    # Sort by amount
    top_categories = sorted(category_amounts.items(), key=lambda x: x[1], reverse=True)[:10]
    
    df_top = pd.DataFrame([
        {
            'Catégorie': cat,
            'Transactions': category_counts[cat],
            'Montant Total': f"€{amount:,.2f}",
            'Montant Moyen': f"€{amount / category_counts[cat]:,.2f}"
        }
        for cat, amount in top_categories
    ])
    
    st.dataframe(df_top, hide_index=True, use_container_width=True)


if __name__ == "__main__":
    main()
