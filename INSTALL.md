# 🚀 Installation et Démarrage Rapide

## Prérequis

- **Python 3.9+** (vérifier avec `python3 --version`)
- **PostgreSQL 14+** (installé et en cours d'exécution)
- **Git** (pour cloner le projet)

## Installation Rapide

### 1. Installation Initiale (une seule fois)

```bash
# Rendre le script exécutable
chmod +x setup.sh

# Lancer l'installation
./setup.sh
```

Ce script va :
- ✅ Créer un environnement virtuel Python (venv)
- ✅ Installer toutes les dépendances
- ✅ Créer le fichier .env
- ✅ Initialiser la base de données PostgreSQL
- ✅ Créer le schéma (tables, indexes, triggers)

**Durée : 2-3 minutes**

### 2. Lancement de l'Application

```bash
./start.sh
```

Ce script va :
- ✅ Activer l'environnement virtuel
- ✅ Vérifier la base de données
- ✅ Lancer Streamlit

L'application s'ouvrira automatiquement sur **http://localhost:8501**

## Installation Manuelle (alternative)

Si vous préférez faire les étapes manuellement :

### 1. Créer l'environnement virtuel

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Installer les dépendances

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configurer la base de données

```bash
# Copier le fichier de configuration
cp .env.example .env

# Éditer si nécessaire
nano .env
```

### 4. Installer PostgreSQL (si pas déjà installé)

#### Sur Ubuntu/Debian
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo service postgresql start
```

#### Sur macOS
```bash
brew install postgresql@14
brew services start postgresql@14
```

### 5. Initialiser la base de données

```bash
python scripts/setup_db.py
```

### 6. Lancer l'application

```bash
streamlit run src/ui/Home.py
```

## Configuration PostgreSQL

### Créer l'utilisateur manuellement (si nécessaire)

```bash
# Se connecter à PostgreSQL
sudo -u postgres psql

# Dans psql :
CREATE USER accounting_user WITH PASSWORD 'accounting_password';
ALTER USER accounting_user CREATEDB;
\q
```

### Modifier les credentials

Éditer le fichier `.env` :

```bash
DB_HOST=localhost
DB_PORT=5432
DB_NAME=accounting
DB_USER=accounting_user
DB_PASSWORD=votre_mot_de_passe
```

## Vérification de l'Installation

### 1. Tester la connexion DB

```bash
source venv/bin/activate
python -c "from src.infrastructure.database.connection import get_database; db = get_database(); db.connect(); print('✓ Connexion réussie')"
```

### 2. Vérifier les dépendances

```bash
source venv/bin/activate
pip list | grep -E "streamlit|plotly|psycopg2|pandas"
```

Vous devriez voir :
- streamlit >= 1.32.0
- plotly >= 5.18.0
- psycopg2-binary >= 2.9.9
- pandas >= 2.2.0

## Utilisation Quotidienne

```bash
# Lancer l'app
./start.sh

# Ou manuellement
source venv/bin/activate
streamlit run src/ui/Home.py
```

## Troubleshooting

### Erreur "python3: command not found"

```bash
# Installer Python
sudo apt install python3 python3-venv python3-pip
```

### Erreur "psql: command not found"

```bash
# Installer PostgreSQL
sudo apt install postgresql postgresql-contrib
sudo service postgresql start
```

### Erreur "connection refused" (PostgreSQL)

```bash
# Vérifier que PostgreSQL est en cours d'exécution
sudo service postgresql status

# Démarrer si nécessaire
sudo service postgresql start
```

### Erreur "permission denied" sur les scripts

```bash
chmod +x setup.sh start.sh
```

### Les imports Python échouent

```bash
# Activer l'environnement virtuel
source venv/bin/activate

# Réinstaller les dépendances
pip install -r requirements.txt
```

### Streamlit ne démarre pas

```bash
# Vérifier que Streamlit est installé
source venv/bin/activate
pip show streamlit

# Réinstaller si nécessaire
pip install --upgrade streamlit
```

## Structure après Installation

```
Accounting/
├── venv/                    # Environnement virtuel Python
├── .env                     # Configuration (credentials DB)
├── setup.sh                 # Script d'installation (1 fois)
├── start.sh                 # Script de lancement (tous les jours)
├── requirements.txt         # Dépendances Python
└── src/                     # Code source
```

## Désinstallation

Pour supprimer complètement l'application :

```bash
# Supprimer l'environnement virtuel
rm -rf venv

# Supprimer la base de données
sudo -u postgres psql -c "DROP DATABASE accounting;"
sudo -u postgres psql -c "DROP USER accounting_user;"

# Supprimer les fichiers (optionnel)
rm -rf ~/Documents/Accounting
```

## Mise à Jour

Pour mettre à jour l'application après un `git pull` :

```bash
source venv/bin/activate
pip install -r requirements.txt --upgrade
```

## Commandes Utiles

```bash
# Activer l'environnement
source venv/bin/activate

# Désactiver l'environnement
deactivate

# Voir les packages installés
pip list

# Lancer les tests
pytest

# Effacer le cache Streamlit
streamlit cache clear
```

## Support

En cas de problème :

1. Vérifier que PostgreSQL est démarré : `sudo service postgresql status`
2. Vérifier que l'environnement virtuel est activé : `which python` (doit afficher le chemin vers venv)
3. Vérifier les logs dans le terminal
4. Consulter le fichier `.env` pour les credentials DB

---

**Prêt à commencer !** 🎉

Lancez simplement `./start.sh` et importez vos données CSV depuis la page "Import".
