# Accounting - Personal Finance BI Dashboard

Application web locale de suivi financier personnel avec import CSV multi-banques, interface BI professionnelle et visualisations interactives.

## ✨ Fonctionnalités

### Interface Multi-Pages Professionnelle
- **Dashboard Exécutif** : Vue d'ensemble avec KPIs et graphiques interactifs
- **Analyse Dépenses** : Analyse approfondie des patterns de dépenses
- **Analyse Revenus** : Suivi détaillé des sources de revenus
- **Gestion Transactions** : CRUD complet avec recherche avancée
- **Import & Config** : Import CSV multi-banques avec aperçu

### Fonctionnalités Techniques
- Import CSV depuis Banxo et Boursobank
- Normalisation automatique des formats bancaires
- CRUD complet (créer, modifier, supprimer, recatégoriser)
- 15+ visualisations interactives Plotly
- Filtres avancés et recherche textuelle
- Export CSV sur toutes les pages
- Stockage persistant PostgreSQL
- Interface Streamlit moderne et responsive

## 🏗️ Architecture

Clean Architecture avec séparation claire des couches :

```
src/
├── domain/          # Entités métier (Transaction, repositories)
├── services/        # Logique applicative (TransactionService, ImportService, AnalyticsService)
├── infrastructure/  # DB, parsers CSV (Banxo, Boursobank)
└── ui/              # Interface Streamlit multi-pages
    ├── Home.py                    # Dashboard exécutif
    ├── pages/                     # Pages thématiques
    │   ├── 1_💸_Dépenses.py
    │   ├── 2_💰_Revenus.py
    │   ├── 3_📋_Transactions.py
    │   └── 4_📁_Import.py
    ├── components/                # Composants réutilisables
    │   ├── sidebar.py
    │   ├── metrics.py
    │   └── charts.py
    └── utils/
        └── session.py
```

## 🚀 Installation Rapide

### Prérequis

- Python 3.9+
- PostgreSQL 14+
- Git

### Installation en 2 commandes

```bash
# 1. Installation initiale (une seule fois)
./setup.sh

# 2. Lancement de l'application
./start.sh
```

L'application s'ouvre automatiquement sur **http://localhost:8501**

📖 **Documentation complète** : Voir [INSTALL.md](INSTALL.md) pour l'installation détaillée

## 📊 Utilisation

### Première Utilisation

1. **Lancer l'app** : `./start.sh`
2. **Aller sur la page "Import"** (navigation sidebar)
3. **Sélectionner votre banque** (Banxo ou Boursobank)
4. **Uploader votre fichier CSV**
5. **Cliquer sur "Importer"**
6. **Explorer vos données** dans les différentes pages !

### Navigation

L'application propose 5 pages accessibles via la sidebar :

- **🏠 Home** : Dashboard exécutif avec KPIs et graphiques
- **💸 Dépenses** : Analyse détaillée des dépenses par catégorie
- **💰 Revenus** : Suivi et analyse des sources de revenus  
- **📋 Transactions** : Recherche, modification et gestion des transactions
- **📁 Import** : Import CSV et configuration

### Exemples d'Analyses

**Dashboard Exécutif** :
- Taux d'épargne mensuel
- Évolution du solde cumulé
- Comparaison revenus vs dépenses
- Top 10 marchands

**Analyse Dépenses** :
- Dépenses par catégorie (évolution temporelle)
- Patterns par jour de semaine
- Détail par catégorie avec top transactions

**Gestion Transactions** :
- Recherche par date, catégorie, banque, texte
- Recatégorisation en masse
- Suppression avec confirmation
- Export CSV filtré

## 🎨 Captures d'Écran

Voir [QUICKSTART_NEW_UI.md](QUICKSTART_NEW_UI.md) pour une présentation complète de l'interface.

## 📚 Documentation

- **[INSTALL.md](INSTALL.md)** : Guide d'installation détaillé
- **[QUICKSTART_NEW_UI.md](QUICKSTART_NEW_UI.md)** : Guide complet de la nouvelle interface
- **[UI_README.md](UI_README.md)** : Documentation technique de l'UI

## 🔧 Configuration

### Base de Données

Par défaut, l'application utilise ces paramètres (modifiables dans `.env`) :

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=accounting
DB_USER=accounting_user
DB_PASSWORD=accounting_password
```

### Formats CSV Supportés

**Banxo** :
```csv
Date de comptabilisation;Libelle simplifie;...;Debit;Credit;...
01/10/2024;RESTAURANT;...;-15.00;;...
```

**Boursobank** :
```csv
dateOp;dateVal;label;category;amount
15/01/2024;15/01/2024;VIREMENT SALAIRE;Revenus;2500.00
```

## 🧪 Tests

```bash
source venv/bin/activate

# Lancer tous les tests
pytest

# Avec coverage
pytest --cov=src --cov-report=html

# Tests spécifiques
pytest tests/unit/test_transaction.py
```

## 🛠️ Développement

```bash
# Cloner le repo
git clone <repo-url>
cd Accounting

# Créer l'environnement virtuel
python3 -m venv venv

# Activer l'environnement
source venv/bin/activate  # Linux/macOS
# ou
venv\Scripts\activate     # Windows

# Installer les dépendances
pip install -r requirements.txt
```

### 2. Installer PostgreSQL (si nécessaire)

#### Sur Ubuntu/Debian

```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

#### Sur macOS avec Homebrew

```bash
brew install postgresql@14
brew services start postgresql@14
```

### 3. Initialiser PostgreSQL

```bash
# Exécuter le script d'initialisation (crée l'utilisateur et la base)
./scripts/init_postgres.sh
```

Ce script va :
- Vérifier que PostgreSQL est en cours d'exécution
- Créer l'utilisateur `accounting_user`
- Créer la base de données `accounting`
- Configurer les privilèges appropriés

### 4. Configurer l'application

```bash
# Le fichier .env a déjà été créé, éditez-le si besoin
nano .env
```

### 5. Créer le schéma de la base de données

```bash
# Exécuter le script de setup
python scripts/setup_db.py
```

Ce script va :
- Vérifier la connexion à PostgreSQL
- Créer le schéma (table transactions, indexes, triggers)

## Utilisation

### Lancer l'application

#### Méthode 1 : Avec le script de lancement (Recommandé)

```bash
./scripts/run_app.sh
```

Ce script vérifie automatiquement que tout est configuré correctement avant de lancer l'application.

#### Méthode 2 : Manuellement

```bash
# Activer l'environnement virtuel
source accounting/bin/activate  # ou votre nom d'environnement

# Lancer streamlit
streamlit run src/ui/app.py
```

L'application sera accessible sur : `http://localhost:8501`

**Note :** Si vous voyez l'erreur "ModuleNotFoundError: No module named 'streamlit'", c'est que votre environnement virtuel n'est pas activé. Utilisez le script `run_app.sh` ou activez l'environnement manuellement.

### Importer des transactions

1. Aller sur la page "Import CSV"
2. Sélectionner votre banque (Banxo ou Boursobank)
3. Uploader votre fichier CSV
4. Cliquer sur "Import Transactions"

### Naviguer dans l'app

- **Dashboard** : Vue d'ensemble avec métriques et graphiques
- **Transactions** : Liste complète avec filtres et actions CRUD
- **Import CSV** : Import de nouvelles données
- **Analytics** : Analyses approfondies et tendances mensuelles

## Tests

```bash
# Lancer tous les tests
pytest

# Avec coverage
pytest --cov=src --cov-report=html

# Tests spécifiques
pytest tests/unit/test_transaction.py
pytest tests/unit/test_banxo_parser.py
```

## Structure des données

### Format CSV Banxo

```csv
Date de comptabilisation;Libelle simplifie;Libelle operation;...;Debit;Credit;...
01/10/2024;RESTAURANT;CB RESTAURANT FACT 290924;...;-15.00;;...
```

### Format CSV Boursobank

```csv
dateOp;dateVal;label;category;categoryParent;amount
15/01/2024;15/01/2024;VIREMENT SALAIRE;Revenus;Virement;2500.00
```

## Développement

### Ajouter une nouvelle banque

1. Créer un parser dans `src/infrastructure/parsers/`
2. Hériter de `CSVParser`
3. Implémenter `parse()` et `get_bank_name()`
4. Ajouter le parser dans `ImportService`

Exemple :

```python
class MyBankParser(CSVParser):
    def parse(self, file_path: Path) -> List[Transaction]:
        # Votre logique ici
        pass
    
    def get_bank_name(self) -> str:
        return "MyBank"
```

### Ajouter des tests

```python
# tests/unit/test_mybank_parser.py
def test_mybank_parser():
    parser = MyBankParser()
    transactions = parser.parse(Path("test.csv"))
    assert len(transactions) > 0
```

## Commandes utiles

```bash
# Lancer l'application (Recommandé)
./scripts/run_app.sh

# Activer l'environnement (conda)
conda activate accounting

# Activer l'environnement (venv)
source accounting/bin/activate  # Linux/macOS

# Lancer l'app manuellement (avec env activé et PYTHONPATH configuré)
export PYTHONPATH="$PWD:$PYTHONPATH"
streamlit run src/ui/app.py

# Lancer les tests (avec env activé)
export PYTHONPATH="$PWD:$PYTHONPATH"
pytest -v

# Réinitialiser la DB (si nécessaire)
./scripts/init_postgres.sh
python scripts/setup_db.py

# Exporter l'environnement conda
conda env export > environment.yml

# Exporter les dépendances pip
pip freeze > requirements.txt
```

## Dépendances principales

- **Streamlit** : Interface web interactive
- **PostgreSQL** : Base de données relationnelle
- **Psycopg2** : Connecteur PostgreSQL pour Python
- **Pandas** : Manipulation de données
- **Plotly** : Visualisations interactives
- **Pytest** : Tests unitaires

## Troubleshooting

### Erreur de connexion PostgreSQL

```bash
# Vérifier que PostgreSQL tourne (Ubuntu/Linux)
sudo systemctl status postgresql

# Redémarrer PostgreSQL (Ubuntu/Linux)
sudo systemctl restart postgresql

# Vérifier que PostgreSQL tourne (macOS)
brew services list

# Redémarrer PostgreSQL (macOS)
brew services restart postgresql@14

# Vérifier les credentials
psql -U accounting_user -d accounting -h localhost
```

### Erreur "role accounting_user does not exist"

Lancez le script d'initialisation :

```bash
./scripts/init_postgres.sh
```

### Erreur d'import

Vérifier que le PYTHONPATH inclut le projet :

```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Tests qui échouent

```bash
# Avec conda - Réinstaller les dépendances
conda env update -f environment.yml --prune

# Avec venv - Réinstaller les dépendances
pip install -r requirements.txt --upgrade

# Vérifier la version Python
python --version  # Doit être 3.11+
```

## Roadmap / Améliorations futures

Voir section "Améliorations futures" ci-dessous pour les prochaines étapes.

## Licence

MIT

## Contact

Pour toute question ou contribution, ouvrir une issue sur GitHub.
