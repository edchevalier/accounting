#!/bin/bash
# Script pour lancer l'application Accounting avec Streamlit

set -e

# Détection du répertoire du script
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/.." && pwd )"

cd "$PROJECT_ROOT"

echo "============================================================"
echo "Lancement de l'application Accounting"
echo "============================================================"
echo ""

# Vérifier si l'environnement virtuel existe
if [ ! -d "accounting" ]; then
    echo "✗ Environnement virtuel 'accounting' introuvable"
    echo ""
    echo "Veuillez créer l'environnement virtuel d'abord :"
    echo "  python3 -m venv accounting"
    echo "  source accounting/bin/activate"
    echo "  pip install -r requirements.txt"
    exit 1
fi

# Vérifier si le fichier .env existe
if [ ! -f ".env" ]; then
    echo "⚠ Fichier .env introuvable"
    echo "Création à partir de .env.example..."
    cp .env.example .env
    echo "✓ Fichier .env créé"
    echo ""
fi

# Vérifier si PostgreSQL est accessible
echo "Vérification de la connexion PostgreSQL..."
if ! ./accounting/bin/python3 -c "import psycopg2; from dotenv import load_dotenv; import os; load_dotenv(); psycopg2.connect(host=os.getenv('DB_HOST', 'localhost'), port=int(os.getenv('DB_PORT', '5432')), database=os.getenv('DB_NAME', 'accounting'), user=os.getenv('DB_USER', 'accounting_user'), password=os.getenv('DB_PASSWORD', 'accounting_password')).close(); print('✓ Connexion PostgreSQL OK')" 2>/dev/null; then
    echo "✗ Impossible de se connecter à PostgreSQL"
    echo ""
    echo "Assurez-vous que :"
    echo "  1. PostgreSQL est en cours d'exécution : sudo systemctl status postgresql"
    echo "  2. La base de données est initialisée : ./scripts/init_postgres.sh"
    echo "  3. Le schéma est créé : python scripts/setup_db.py"
    echo ""
    exit 1
fi

echo ""
echo "Démarrage de Streamlit..."
echo "L'application sera accessible sur : http://localhost:8501"
echo ""
echo "Appuyez sur Ctrl+C pour arrêter l'application"
echo ""

# Ajouter le répertoire du projet au PYTHONPATH
export PYTHONPATH="$PROJECT_ROOT:$PYTHONPATH"

# Lancer streamlit avec l'environnement virtuel
exec ./accounting/bin/streamlit run src/ui/app.py
