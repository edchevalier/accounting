"""
Accounting - Personal Finance BI Dashboard
===========================================

NOUVELLE INTERFACE UI PROFESSIONNELLE
--------------------------------------

L'application a été reconstruite avec une interface multi-pages moderne et professionnelle.

STRUCTURE DE L'APPLICATION
---------------------------

📊 Home (Dashboard Exécutif)
  - KPIs principaux (Revenus, Dépenses, Solde Net, Taux d'Épargne)
  - Évolution du solde cumulé
  - Comparaison mensuelle Revenus vs Dépenses
  - Répartition des dépenses par catégorie
  - Top 10 marchands
  - Statistiques rapides

💸 Dépenses (Analyse Approfondie)
  - Vue d'ensemble des dépenses
  - Évolution par catégorie (graphique linéaire)
  - Patterns de dépenses par jour de semaine
  - Répartition par catégorie (donut chart)
  - Top catégories avec pourcentages
  - Détail expandable par catégorie

💰 Revenus (Analyse des Revenus)
  - KPIs des revenus
  - Évolution mensuelle avec ligne de moyenne
  - Revenus par source (barres horizontales)
  - Répartition des sources (pie chart)
  - Statistiques (max, min, médiane, écart-type)
  - Liste détaillée des transactions
  - Export CSV

📋 Transactions (Gestion CRUD)
  - Recherche avancée avec filtres multiples
    * Date de début/fin
    * Catégorie
    * Banque
    * Recherche textuelle
  - Affichage tableau avec toutes les transactions
  - Actions:
    * Recatégoriser (par ID)
    * Consulter détails
    * Supprimer (avec confirmation)
  - Statistiques sur la sélection
  - Export CSV

📁 Import & Configuration
  - Import CSV (Banxo et Boursobank)
    * Sélection banque
    * Upload fichier
    * Aperçu des données
    * Import avec résumé
  - Configuration
    * Info base de données
    * Test connexion
    * Gestion catégories
    * Options export
  - Statistiques DB
    * Métriques globales
    * Période couverte
    * Répartition par banque
    * Top 10 catégories

LANCEMENT
---------

1. Méthode rapide:
   ./start.sh

2. Méthode manuelle:
   conda activate accounting
   streamlit run src/ui/Home.py

L'application s'ouvrira automatiquement dans votre navigateur sur http://localhost:8501

NAVIGATION
----------

Streamlit crée automatiquement la navigation dans la sidebar à partir des fichiers dans pages/:
- Home.py → Page d'accueil (Dashboard)
- pages/1_💸_Dépenses.py → Page Dépenses
- pages/2_💰_Revenus.py → Page Revenus
- pages/3_📋_Transactions.py → Page Transactions
- pages/4_📁_Import.py → Page Import

COMPOSANTS RÉUTILISABLES
-------------------------

src/ui/components/
  - sidebar.py : Sidebar avec branding et stats
  - metrics.py : Composants KPI cards
  - charts.py : Graphiques Plotly (évolution, donut, trends, heatmap)

src/ui/utils/
  - session.py : Gestion de l'état de session Streamlit

BONNES PRATIQUES IMPLÉMENTÉES
------------------------------

✅ Architecture multi-pages (scalable)
✅ Composants réutilisables (DRY)
✅ Session state management
✅ Caching des services (@st.cache_resource)
✅ Filtres avancés sur toutes les pages
✅ Visualisations interactives (Plotly)
✅ Export CSV
✅ Confirmation pour actions destructives
✅ Messages d'erreur clairs
✅ Responsive design
✅ Navigation intuitive
✅ KPIs métier pertinents

PROCHAINES ÉTAPES
------------------

Pour ajouter une nouvelle page thématique:

1. Créer un fichier dans src/ui/pages/
   Exemple: 5_📈_Épargne.py

2. Utiliser la structure standard:
   ```python
   import streamlit as st
   from src.ui.utils.session import init_session_state
   from src.ui.components.sidebar import render_sidebar
   
   st.set_page_config(title="Ma Page", page_icon="📈", layout="wide")
   init_session_state()
   services = render_sidebar()
   
   def main():
       st.title("📈 Ma Page")
       # Votre contenu ici
   
   if __name__ == "__main__":
       main()
   ```

3. La page apparaîtra automatiquement dans la navigation

AMÉLIORATION CONTINUE
----------------------

L'UI suit les principes BI modernes:
- KPIs en haut de page
- Visualisations interactives
- Drill-down possible
- Filtres contextuels
- Export des données
- Performance optimisée
"""
