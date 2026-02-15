#!/bin/bash
# Script pour lancer les tests avec pytest

set -e

# Détection du répertoire du script
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/.." && pwd )"

cd "$PROJECT_ROOT"

echo "============================================================"
echo "Lancement des tests"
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

# Ajouter le répertoire du projet au PYTHONPATH
export PYTHONPATH="$PROJECT_ROOT:$PYTHONPATH"

# Lancer pytest avec l'environnement virtuel
echo "Exécution des tests..."
echo ""

# Si des arguments sont fournis, les passer à pytest
if [ $# -eq 0 ]; then
    # Pas d'arguments : lancer tous les tests avec verbose
    exec ./accounting/bin/pytest -v
else
    # Avec arguments : les passer à pytest
    exec ./accounting/bin/pytest "$@"
fi
